from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from typing import Iterable

class Severity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class ValidationIssue:
    severity: Severity
    code: str
    message: str
    dataset: str | None = None
    rows: tuple[int, ...] = ()

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["severity"] = self.severity.value
        result["rows"] = list(self.rows)
        return result


@dataclass
class ValidationReport:
    issues: list[ValidationIssue]

    def __init__(self, issues: Iterable[ValidationIssue] = ()) -> None:
        self.issues = list(issues)

    def add(
        self,
        severity: Severity,
        code: str,
        message: str,
        dataset: str | None = None,
        rows: Iterable[int] = (),
    ) -> None:
        self.issues.append(
            ValidationIssue(
                severity=severity,
                code=code,
                message=message,
                dataset=dataset,
                rows=tuple(sorted(set(rows))),
            )
        )

    def extend(self, other: "ValidationReport") -> None:
        self.issues.extend(other.issues)

    @property
    def critical(self) -> list[ValidationIssue]:
        return [
            issue
            for issue in self.issues
            if issue.severity == Severity.CRITICAL
        ]

    @property
    def warnings(self) -> list[ValidationIssue]:
        return [
            issue
            for issue in self.issues
            if issue.severity == Severity.WARNING
        ]

    @property
    def informational(self) -> list[ValidationIssue]:
        return [
            issue
            for issue in self.issues
            if issue.severity == Severity.INFO
        ]

    @property
    def is_valid(self) -> bool:
        return not self.critical

    def to_dict(self) -> dict[str, object]:
        return {
            "valid": self.is_valid,
            "summary": {
                "critical": len(self.critical),
                "warnings": len(self.warnings),
                "informational": len(self.informational),
                "total": len(self.issues),
            },
            "issues": [issue.to_dict() for issue in self.issues],
        }

    def write_json(self, path: str | Path) -> None:
        import json

        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(self.to_dict(), indent=2) + "\n")

