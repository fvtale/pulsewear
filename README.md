# pulsewear

![A heartbeat trace shaped like a city skyline](pulsewear.png)

A live dashboard for simulated wearable sensor data, built with [Streamlit](https://streamlit.io). It generates heart rate and temperature readings once a second, charts them, and flags values that go out of range.

The data is simulated and the limits are illustrative. This is a demo, not medical advice.

## Features

- Heart rate and temperature that drift realistically, with rest, exercise and recovery
- Current values, 30-second averages and a list of out-of-range alerts
- Start, pause and reset, plus a button to trigger an anomaly
- CSV download of the stored history (the last 600 readings)

## Run it

Requires Python 3.11 or later. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS or Linux, use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Dashboard and controls |
| `sensor_simulation.py` | Simulated sensor |
| `analytics.py` | Limits, averages and alerts |
| `tests/` | Automated tests |
