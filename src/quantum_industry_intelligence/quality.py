from __future__ import annotations

import compileall
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.pipelines.run_pipeline import run_pipeline
from quantum_industry_intelligence.validation.pipeline import run_validation


def run_quality_checks() -> dict[str, object]:
    if str(PROJECT_PATHS.root) not in sys.path:
        sys.path.insert(0, str(PROJECT_PATHS.root))

    source_directory = PROJECT_PATHS.root / "src"
    dashboard_directory = PROJECT_PATHS.root / "dashboard"
    compile_success = (
        compileall.compile_dir(str(source_directory), quiet=1)
        and compileall.compile_dir(str(dashboard_directory), quiet=1)
    )

    stream = io.StringIO()
    suite = unittest.defaultTestLoader.discover(
        str(PROJECT_PATHS.root / "tests"),
        pattern="test*.py",
    )
    result = unittest.TextTestRunner(
        stream=stream,
        verbosity=1,
    ).run(suite)

    validation = run_validation()
    with tempfile.TemporaryDirectory() as temporary_directory:
        manifest = run_pipeline(
            Path(temporary_directory) / "analytical"
        )

    report = {
        "status": (
            "pass"
            if compile_success
            and result.wasSuccessful()
            and validation.is_valid
            and manifest["status"] == "success"
            else "fail"
        ),
        "compile_success": compile_success,
        "tests": {
            "run": result.testsRun,
            "failures": len(result.failures),
            "errors": len(result.errors),
            "successful": result.wasSuccessful(),
            "output": stream.getvalue(),
        },
        "validation": {
            "is_valid": validation.is_valid,
            "critical": len(validation.critical),
            "warnings": len(validation.warnings),
            "informational": len(validation.informational),
        },
        "pipeline": {
            "status": manifest["status"],
            "metrics": manifest["metrics"],
        },
    }

    output_path = PROJECT_PATHS.root / "reports" / "quality_report.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    report = run_quality_checks()
    print(
        f"Quality {'PASS' if report['status'] == 'pass' else 'FAIL'}:"
        f" {report['tests']['run']} tests,"
        f" {report['validation']['critical']} critical validation issues"
    )
    print(
        PROJECT_PATHS.root / "reports" / "quality_report.json"
    )
    if report["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
