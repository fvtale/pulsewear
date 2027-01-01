"""Simulated wearable sensor: heart rate and body temperature that drift over time."""
import random
import time

import pandas as pd

# Resting point that each signal drifts towards, per activity.
TARGETS = {
    "rest": {"heart_rate": 68.0, "temperature": 36.7},
    "exercise": {"heart_rate": 140.0, "temperature": 37.3},
}
# Share of the gap to the target closed by each reading, and random variation per reading.
DRIFT = {"heart_rate": 0.08, "temperature": 0.02}
NOISE = {"heart_rate": 1.2, "temperature": 0.02}

# A temporary offset on one signal, large enough to leave the normal range.
ANOMALIES = {
    "heart_rate": 50.0,
    "temperature": 1.8,
}
ANOMALY_READINGS = (8, 15)
ANOMALY_CHANCE = 0.01

# After exercise, heart rate counts as "recovery" until it falls to this level.
RECOVERED_HEART_RATE = 90.0


class SensorSimulator:
    """Produces one reading per call to read(). The caller decides how often to call it."""

    def __init__(self, activity="rest", random_anomalies=True, seed=None):
        self.activity = activity
        self.random_anomalies = random_anomalies
        self._rng = random.Random(seed)
        self._level = dict(TARGETS[activity])
        self._anomaly = None
        self._anomaly_left = 0

    def trigger_anomaly(self, signal=None):
        """Push one signal out of range for the next few readings."""
        self._anomaly = signal or self._rng.choice(list(ANOMALIES))
        self._anomaly_left = self._rng.randint(*ANOMALY_READINGS)

    def read(self, timestamp=None):
        for signal, target in TARGETS[self.activity].items():
            gap = target - self._level[signal]
            self._level[signal] += DRIFT[signal] * gap + self._rng.gauss(0, NOISE[signal])

        if (
            self.random_anomalies
            and self._anomaly_left == 0
            and self._rng.random() < ANOMALY_CHANCE
        ):
            self.trigger_anomaly()

        values = dict(self._level)
        if self._anomaly_left > 0:
            values[self._anomaly] += ANOMALIES[self._anomaly]
            self._anomaly_left -= 1

        return {
            "timestamp": timestamp if timestamp is not None else pd.Timestamp.now(),
            "activity": self._reported_activity(),
            "heart_rate": round(values["heart_rate"]),
            "temperature": round(values["temperature"], 1),
        }

    def _reported_activity(self):
        if self.activity == "rest" and self._level["heart_rate"] > RECOVERED_HEART_RATE:
            return "recovery"
        return self.activity


if __name__ == "__main__":
    simulator = SensorSimulator()
    for _ in range(10):
        print(simulator.read())
        time.sleep(1)
