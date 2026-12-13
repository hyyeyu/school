"""Summarize locally exported CTA experiment events for a 14-day UTC window."""

from __future__ import annotations

import argparse
import json
from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

EXPERIMENT_ID = "estimate_cta"
VARIANTS = ("control", "variant")
MEASURED_EVENTS = {
    "estimate_started": "started_users",
    "estimate_completed": "completed_users",
    "result_copied": "copied_users",
}


def _validate_window(start: date, end: date) -> None:
    if (end - start).days != 13:
        raise ValueError("실험 기간은 UTC 기준 연속 14일이어야 합니다.")


def analyze_events(
    events: Iterable[Mapping[str, Any]],
    start: date,
    end: date,
) -> dict[str, Any]:
    """Calculate unique-user funnel rates from production events in a 14-day window."""
    _validate_window(start, end)
    exposure_by_user: dict[str, str] = {}
    actions_by_user: dict[str, set[str]] = {}

    for event in events:
        if not isinstance(event, Mapping):
            raise ValueError("이벤트는 JSON 객체여야 합니다.")
        if event.get("environment") != "production":
            continue
        if event.get("experiment_id") != EXPERIMENT_ID:
            continue

        timestamp = event.get("timestamp")
        user_id = event.get("user_id")
        variant = event.get("variant")
        name = event.get("name")
        if not all(isinstance(value, str) and value for value in (timestamp, user_id)):
            continue
        try:
            event_date = date.fromisoformat(timestamp[:10])
        except ValueError as error:
            raise ValueError(f"잘못된 이벤트 timestamp: {timestamp}") from error
        if not start <= event_date <= end:
            continue

        if name == "experiment_exposure":
            if variant not in VARIANTS:
                raise ValueError(f"알 수 없는 실험 그룹: {variant}")
            prior_variant = exposure_by_user.setdefault(user_id, variant)
            if prior_variant != variant:
                raise ValueError(f"사용자 {user_id}가 여러 실험 그룹에 배정되었습니다.")
            actions_by_user.setdefault(user_id, set())
        elif name in MEASURED_EVENTS and user_id in exposure_by_user:
            if variant != exposure_by_user[user_id]:
                raise ValueError(f"사용자 {user_id}의 이벤트 그룹이 배정과 다릅니다.")
            actions_by_user[user_id].add(name)

    variants: dict[str, dict[str, int | float]] = {}
    for variant in VARIANTS:
        users = {
            user_id: actions
            for user_id, actions in actions_by_user.items()
            if exposure_by_user[user_id] == variant
        }
        exposed = len(users)
        started = sum("estimate_started" in actions for actions in users.values())
        completed = sum("estimate_completed" in actions for actions in users.values())
        copied = sum("result_copied" in actions for actions in users.values())
        variants[variant] = {
            "exposed_users": exposed,
            "started_users": started,
            "completed_users": completed,
            "copied_users": copied,
            "start_rate_pct": round(started / exposed * 100, 2) if exposed else 0,
            "completion_per_exposure_pct": (
                round(completed / exposed * 100, 2) if exposed else 0
            ),
            "completion_per_start_pct": (
                round(completed / started * 100, 2) if started else 0
            ),
            "copy_per_completion_pct": (
                round(copied / completed * 100, 2) if completed else 0
            ),
        }

    return {
        "window_utc": {"start": start.isoformat(), "end": end.isoformat()},
        "variants": variants,
        "variant_minus_control_percentage_points": {
            metric: round(
                variants["variant"][metric] - variants["control"][metric],
                2,
            )
            for metric in (
                "start_rate_pct",
                "completion_per_exposure_pct",
                "completion_per_start_pct",
                "copy_per_completion_pct",
            )
        },
        "interpretation": (
            "기술 통계만 제공하며, 표본 크기와 편향을 검토하기 전에는 "
            "인과 효과나 통계적 유의성을 주장하지 마세요."
        ),
    }


def _load_exports(paths: list[Path]) -> list[Mapping[str, Any]]:
    events: list[Mapping[str, Any]] = []
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise ValueError(f"{path}: 최상위 JSON 값은 이벤트 배열이어야 합니다.")
        if any(not isinstance(event, Mapping) for event in payload):
            raise ValueError(f"{path}: 각 이벤트는 JSON 객체여야 합니다.")
        events.extend(payload)
    return events


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, required=True, help="첫 UTC 날짜")
    parser.add_argument("--end", type=date.fromisoformat, required=True, help="마지막 UTC 날짜")
    parser.add_argument("exports", nargs="+", type=Path, help="CreatorRate.exportAnalytics() JSON")
    args = parser.parse_args()
    try:
        summary = analyze_events(_load_exports(args.exports), args.start, args.end)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
