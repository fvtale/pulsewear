"""Range checks and summaries for sensor readings.

The limits are illustrative values for a demo, not medical guidance.
"""
import pandas as pd

COLUMNS = ["timestamp", "activity", "heart_rate", "temperature"]

SIGNALS = {
    "heart_rate": {"label": "Heart rate", "unit": "bpm", "format": ".0f"},
    "temperature": {"label": "Temperature", "unit": "°C", "format": ".1f"},
}

# (low, high) per signal and activity. Values equal to a limit are in range.
LIMITS = {
    "heart_rate": {"rest": (50, 100), "exercise": (50, 170), "recovery": (50, 170)},
    "temperature": {
        "rest": (35.5, 38.0),
        "exercise": (35.5, 38.0),
        "recovery": (35.5, 38.0),
    },
}


def to_frame(readings):
    """Readings as a DataFrame that has the expected columns even when empty."""
    return pd.DataFrame(list(readings), columns=COLUMNS)


def check(signal, value, activity):
    """Return "low", "high" or "normal"."""
    low, high = LIMITS[signal][activity]
    if value < low:
        return "low"
    if value > high:
        return "high"
    return "normal"


def with_analysis(df, signal, window_seconds=30):
    """One signal with its limits, status and trailing average for each reading."""
    out = df[["timestamp", "activity"]].copy()
    out["value"] = df[signal].astype(float)
    out["low"] = [float(LIMITS[signal][a][0]) for a in df["activity"]]
    out["high"] = [float(LIMITS[signal][a][1]) for a in df["activity"]]
    out["status"] = [check(signal, v, a) for v, a in zip(df[signal], df["activity"])]
    if out.empty:
        out["average"] = out["value"]
    else:
        rolling = out.set_index("timestamp")["value"].rolling(f"{window_seconds}s")
        out["average"] = rolling.mean().to_numpy()
    return out


def find_alerts(df):
    """Group consecutive out-of-range readings into alerts, newest first."""
    alerts = []
    for signal, info in SIGNALS.items():
        data = with_analysis(df, signal)
        run_id = (data["status"] != data["status"].shift()).cumsum()
        for _, run in data.groupby(run_id):
            status = run["status"].iloc[0]
            if status == "normal":
                continue
            alerts.append(
                {
                    "signal": info["label"],
                    "status": status,
                    "start": run["timestamp"].iloc[0],
                    "readings": len(run),
                    "extreme": run["value"].max() if status == "high" else run["value"].min(),
                    "unit": info["unit"],
                    "ongoing": run.index[-1] == data.index[-1],
                }
            )
    return sorted(alerts, key=lambda a: a["start"], reverse=True)
