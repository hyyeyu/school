"""Tests for local CTA experiment event analysis."""

import unittest
from datetime import date

from scripts.analyze_experiment import analyze_events

START = date(2026, 12, 1)
END = date(2026, 12, 14)


def event(user_id: str, name: str, variant: str, timestamp: str = "2026-12-03T12:00:00Z"):
    return {
        "name": name,
        "timestamp": timestamp,
        "environment": "production",
        "user_id": user_id,
        "experiment_id": "estimate_cta",
        "variant": variant,
    }


class ExperimentAnalysisTests(unittest.TestCase):
    def test_calculates_unique_user_funnel_rates_and_variant_lift(self) -> None:
        events = [
            event("control-1", "experiment_exposure", "control"),
            event("control-1", "estimate_started", "control"),
            event("control-1", "estimate_completed", "control"),
            event("control-1", "estimate_completed", "control"),
            event("variant-1", "experiment_exposure", "variant"),
            event("variant-1", "estimate_started", "variant"),
            event("variant-1", "estimate_completed", "variant"),
            event("variant-1", "result_copied", "variant"),
            event("variant-2", "experiment_exposure", "variant"),
        ]

        summary = analyze_events(events, START, END)

        self.assertEqual(summary["variants"]["control"]["exposed_users"], 1)
        self.assertEqual(summary["variants"]["control"]["completed_users"], 1)
        self.assertEqual(summary["variants"]["variant"]["exposed_users"], 2)
        self.assertEqual(summary["variants"]["variant"]["completed_users"], 1)
        self.assertEqual(summary["variants"]["variant"]["copy_per_completion_pct"], 100)
        self.assertEqual(
            summary["variant_minus_control_percentage_points"][
                "completion_per_exposure_pct"
            ],
            -50,
        )

    def test_ignores_nonproduction_events_and_events_outside_the_window(self) -> None:
        events = [
            event("dev", "experiment_exposure", "control"),
            {
                **event("dev", "experiment_exposure", "control"),
                "environment": "development",
            },
            event("late", "experiment_exposure", "variant", "2026-12-15T00:00:00Z"),
        ]

        summary = analyze_events(events, START, END)

        self.assertEqual(summary["variants"]["control"]["exposed_users"], 1)
        self.assertEqual(summary["variants"]["variant"]["exposed_users"], 0)

    def test_requires_exactly_fourteen_utc_calendar_days(self) -> None:
        with self.assertRaisesRegex(ValueError, "14일"):
            analyze_events([], START, date(2026, 12, 13))

    def test_rejects_variant_changes_for_one_participant(self) -> None:
        events = [
            event("one-user", "experiment_exposure", "control"),
            event("one-user", "estimate_started", "variant"),
        ]

        with self.assertRaisesRegex(ValueError, "배정과 다릅니다"):
            analyze_events(events, START, END)


if __name__ == "__main__":
    unittest.main()
