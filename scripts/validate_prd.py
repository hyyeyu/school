"""Validate the chapter structure and traceability of a lean PRD."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

CHAPTERS = {
    "00-overview.md": ("## 한 줄 요약", "## 대상 사용자", "## 현재 결정"),
    "01-hypotheses.md": ("## 가설 목록",),
    "02-metrics.md": ("## 핵심 지표",),
    "03-mvp.md": ("## MVP 유형", "## In/Out 범위", "## 성공 기준"),
    "04-experiments.md": ("## 실험 설계",),
    "05-team.md": ("## 역할 및 FTE", "## 역할 예시 비교", "## Pivot 의사결정 규칙"),
    "06-tech-stack.md": ("## 계층별 기술 선택",),
    "07-milestones.md": ("## 검증 마일스톤",),
    "08-pivot-guardrails.md": ("## Pivot 옵션", "## 결정 규칙"),
    "09-cycle-log.md": ("## BML 실행 기록",),
    "10-decisions.md": ("## Pivot/Persevere 결정",),
    "11-retrospective.md": ("## 회고", "## 다음 학습"),
}
ID_PATTERNS = {
    "H": re.compile(r"\bH\d+\b"),
    "M": re.compile(r"\bM\d+\b"),
    "E": re.compile(r"\bE\d+\b"),
    "MS": re.compile(r"\bMS\d+\b"),
    "P": re.compile(r"\bP\d+\b"),
}
DEFINITION_ROWS = re.compile(r"^\|\s*(H\d+|M\d+|E\d+|MS\d+|P\d+)\s*\|")
HYPOTHESIS_ROW = re.compile(r"^\|\s*(H\d+)\s*\|")


def _table_rows(text: str, pattern: re.Pattern[str]) -> dict[str, str]:
    return {
        match.group(1): line
        for line in text.splitlines()
        if (match := pattern.match(line))
    }


def validate_prd(prd_dir: Path) -> list[str]:
    """Return all structural and cross-reference errors in a PRD directory."""
    errors: list[str] = []
    expected_names = set(CHAPTERS)
    actual_names = {path.name for path in prd_dir.glob("*.md")}

    for missing in sorted(expected_names - actual_names):
        errors.append(f"Missing required chapter: {missing}")
    for extra in sorted(actual_names - expected_names):
        errors.append(f"Unexpected Markdown chapter: {extra}")

    documents: dict[str, str] = {}
    for filename, required_headings in CHAPTERS.items():
        path = prd_dir / filename
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        documents[filename] = text
        for heading in required_headings:
            if heading not in text.splitlines():
                errors.append(f"{filename}: missing heading {heading}")

    if len(documents) != len(CHAPTERS):
        return errors

    definitions = {
        "H": _table_rows(documents["01-hypotheses.md"], HYPOTHESIS_ROW),
        "M": _table_rows(documents["02-metrics.md"], DEFINITION_ROWS),
        "E": _table_rows(documents["04-experiments.md"], DEFINITION_ROWS),
        "MS": _table_rows(documents["07-milestones.md"], DEFINITION_ROWS),
        "P": _table_rows(documents["08-pivot-guardrails.md"], DEFINITION_ROWS),
    }
    all_text = "\n".join(documents.values())
    for prefix, pattern in ID_PATTERNS.items():
        for identifier in sorted(set(pattern.findall(all_text))):
            if identifier not in definitions[prefix]:
                errors.append(f"Undefined {identifier} reference")

    metric_text = documents["02-metrics.md"]
    experiment_text = documents["04-experiments.md"]
    milestone_text = documents["07-milestones.md"]
    pivot_text = documents["08-pivot-guardrails.md"]
    for hypothesis, row in definitions["H"].items():
        required_links = (
            ("M", metric_text, "metric"),
            ("E", experiment_text, "experiment"),
            ("MS", milestone_text, "milestone"),
            ("P", pivot_text, "pivot"),
        )
        for prefix, target_text, label in required_links:
            linked_ids = ID_PATTERNS[prefix].findall(row)
            if not linked_ids:
                errors.append(f"{hypothesis}: missing {label} cross-reference")
            for identifier in linked_ids:
                if identifier not in target_text:
                    errors.append(f"{hypothesis}: {identifier} is absent from {label} chapter")
                elif (
                    hypothesis
                    not in _table_rows(target_text, DEFINITION_ROWS).get(identifier, "")
                ):
                    errors.append(f"{identifier}: missing backlink to {hypothesis}")

    for line_number, line in enumerate(documents["03-mvp.md"].splitlines(), start=1):
        if re.match(r"^\|\s*In\s*\|", line) and not ID_PATTERNS["H"].search(line):
            errors.append(f"03-mvp.md:{line_number}: MVP In item must reference an H#")

    milestone_rows = definitions["MS"]
    for index in range(4):
        milestone = f"MS{index}"
        row = milestone_rows.get(milestone)
        if row is None:
            errors.append(f"07-milestones.md: missing {milestone}")
            continue
        if not ID_PATTERNS["H"].search(row):
            errors.append(f"{milestone}: missing validation hypothesis")
        if not re.search(r"\d", row):
            errors.append(f"{milestone}: missing numeric exit criterion")
        if not ID_PATTERNS["P"].search(row):
            errors.append(f"{milestone}: missing no-go Pivot option")

    stack_header = next(
        (
            line
            for line in documents["06-tech-stack.md"].splitlines()
            if line.startswith("|") and "계층" in line
        ),
        "",
    )
    if len([cell for cell in stack_header.strip("|").split("|") if cell.strip()]) != 6:
        errors.append("06-tech-stack.md: technology table must have exactly six columns")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "prd_dir",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "docs" / "prd",
        help="directory containing the 12 PRD chapters",
    )
    args = parser.parse_args()
    errors = validate_prd(args.prd_dir)
    if errors:
        print("PRD validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"PRD validation passed: {len(CHAPTERS)} chapters and cross-references are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
