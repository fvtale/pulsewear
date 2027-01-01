import pytest

from analytics import LIMITS, check
from sensor_simulation import SensorSimulator


def take(simulator, count):
    return [simulator.read() for _ in range(count)]


def test_same_seed_gives_same_values():
    runs = [
        [(r["heart_rate"], r["temperature"]) for r in take(SensorSimulator(seed=7), 50)]
        for _ in range(2)
    ]
    assert runs[0] == runs[1]


@pytest.mark.parametrize("activity", ["rest", "exercise"])
@pytest.mark.parametrize("seed", range(5))
def test_normal_readings_are_smooth_and_in_range(activity, seed):
    readings = take(SensorSimulator(activity, random_anomalies=False, seed=seed), 600)
    for signal in LIMITS:
        assert all(check(signal, r[signal], r["activity"]) == "normal" for r in readings)
    rates = [r["heart_rate"] for r in readings]
    assert max(abs(b - a) for a, b in zip(rates, rates[1:])) <= 8


@pytest.mark.parametrize("activity", ["rest", "exercise"])
@pytest.mark.parametrize("signal", ["heart_rate", "temperature"])
def test_anomaly_leaves_range_then_ends(activity, signal):
    simulator = SensorSimulator(activity, random_anomalies=False, seed=1)
    simulator.trigger_anomaly(signal)
    statuses = [check(signal, r[signal], r["activity"]) for r in take(simulator, 30)]
    assert 8 <= statuses.count("high") <= 15
    assert statuses[0] == "high" and statuses[-1] == "normal"


def test_stopping_exercise_recovers_without_false_alerts():
    simulator = SensorSimulator("exercise", random_anomalies=False, seed=3)
    take(simulator, 60)
    simulator.activity = "rest"
    readings = take(simulator, 120)
    assert readings[0]["activity"] == "recovery"
    assert readings[-1]["activity"] == "rest"
    assert all(check("heart_rate", r["heart_rate"], r["activity"]) == "normal" for r in readings)
