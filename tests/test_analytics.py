import pandas as pd
import pytest

from analytics import check, find_alerts, to_frame, with_analysis


def frame(rates, activity="rest"):
    start = pd.Timestamp("2027-01-01 12:00:00")
    return to_frame(
        {
            "timestamp": start + pd.Timedelta(seconds=i),
            "activity": activity,
            "heart_rate": rate,
            "temperature": 36.7,
        }
        for i, rate in enumerate(rates)
    )


@pytest.mark.parametrize(
    "value, activity, expected",
    [
        (49, "rest", "low"),
        (50, "rest", "normal"),
        (100, "rest", "normal"),
        (101, "rest", "high"),
        (101, "exercise", "normal"),
        (171, "exercise", "high"),
    ],
)
def test_check_limits(value, activity, expected):
    assert check("heart_rate", value, activity) == expected


def test_average_covers_only_the_window():
    data = with_analysis(frame([60, 70, 80, 90]), "heart_rate", window_seconds=2)
    assert data["average"].tolist() == [60, 65, 75, 85]


def test_consecutive_readings_make_one_alert():
    alerts = find_alerts(frame([70, 110, 120, 70, 45, 40]))
    assert [(a["status"], a["readings"], a["extreme"], a["ongoing"]) for a in alerts] == [
        ("low", 2, 40, True),
        ("high", 2, 120, False),
    ]


def test_empty_history_has_no_alerts():
    assert find_alerts(to_frame([])) == []
