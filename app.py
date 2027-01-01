from collections import deque

import altair as alt
import pandas as pd
import streamlit as st

from analytics import SIGNALS, find_alerts, to_frame, with_analysis
from sensor_simulation import SensorSimulator

INTERVAL_SECONDS = 1.0
MAX_READINGS = 600  # 10 minutes at one reading per second
AVERAGE_SECONDS = 30

COLORS = {
    "light": {"line": "#257de0", "alert": "#dc3c3d", "ink": "#666666", "surface": "#ffffff"},
    "dark": {"line": "#338ced", "alert": "#dc3c3d", "ink": "#9c9c9c", "surface": "#191919"},
}

st.set_page_config(page_title="Pulsewear", page_icon="❤️", layout="wide")

state = st.session_state
if "simulator" not in state:
    state.simulator = SensorSimulator()
    state.readings = deque(maxlen=MAX_READINGS)
    state.running = True


def toggle_running():
    state.running = not state.running


def reset():
    state.simulator = SensorSimulator()
    state.readings.clear()


def take_reading():
    """Add a reading if one is due. Clicks also rerun the page, so check the clock."""
    now = pd.Timestamp.now()
    if state.readings:
        elapsed = (now - state.readings[-1]["timestamp"]).total_seconds()
        if elapsed < INTERVAL_SECONDS * 0.8:
            return
    state.readings.append(state.simulator.read(now))


def signal_chart(data, signal):
    info = SIGNALS[signal]
    colors = COLORS["dark" if st.context.theme.type == "dark" else "light"]
    x = alt.X("timestamp:T", title=None, axis=alt.Axis(format="%H:%M:%S", tickCount=6, grid=False))
    scale = alt.Scale(zero=False, nice=True)
    base = alt.Chart(data).encode(x=x)

    def y(field):
        return alt.Y(f"{field}:Q", title=info["unit"], scale=scale)

    layers = []
    for field, name in (("high", "High"), ("low", "Low")):
        layers.append(
            base.mark_line(
                interpolate="step-after", strokeDash=[6, 4], strokeWidth=1.5, color=colors["ink"]
            ).encode(y=y(field))
        )
        label = f"{name} {data[field].iloc[-1]:{info['format']}}"
        layers.append(
            alt.Chart(data.tail(1))
            .mark_text(align="left", dx=6, color=colors["ink"], fontSize=12)
            .encode(x=x, y=y(field), text=alt.value(label))
        )

    layers.append(
        base.mark_line(strokeWidth=2, strokeJoin="round", strokeCap="round", color=colors["line"])
        .encode(y=y("value"))
    )
    layers.append(
        base.transform_filter("datum.status != 'normal'")
        .mark_point(filled=True, size=64, opacity=1, color=colors["alert"],
                    stroke=colors["surface"], strokeWidth=1)
        .encode(y=y("value"))
    )

    hover = alt.selection_point(
        fields=["timestamp"], nearest=True, on="pointerover", clear="pointerout", empty=False
    )
    layers.append(
        base.mark_rule(color=colors["ink"], strokeWidth=1)
        .encode(
            opacity=alt.condition(hover, alt.value(0.6), alt.value(0)),
            tooltip=[
                alt.Tooltip("timestamp:T", title="Time", format="%H:%M:%S"),
                alt.Tooltip("value:Q", title=f"{info['label']} ({info['unit']})",
                            format=info["format"]),
                alt.Tooltip("average:Q", title=f"{AVERAGE_SECONDS} s average", format=".1f"),
                alt.Tooltip("low:Q", title="Low limit", format=info["format"]),
                alt.Tooltip("high:Q", title="High limit", format=info["format"]),
                alt.Tooltip("activity:N", title="Activity"),
                alt.Tooltip("status:N", title="Status"),
            ],
        )
        .add_params(hover)
    )
    return alt.layer(*layers).properties(height=260)


def show_signal(df, signal):
    info = SIGNALS[signal]
    data = with_analysis(df, signal, AVERAGE_SECONDS)
    latest = data.iloc[-1]

    current, average = st.columns(2)
    current.metric(info["label"], f"{latest['value']:{info['format']}} {info['unit']}")
    average.metric(f"{AVERAGE_SECONDS} s average", f"{latest['average']:.1f} {info['unit']}")
    if latest["status"] == "normal":
        st.success("In range", icon="✅")
    else:
        st.error(f"{latest['status'].capitalize()}: outside the demo range", icon="⚠️")
    st.altair_chart(signal_chart(data, signal), width="stretch", key=f"chart_{signal}")


def show_alerts(df):
    st.subheader("Alerts")
    alerts = find_alerts(df)
    if not alerts:
        st.caption("No out-of-range readings in the stored history.")
        return
    rows = [
        {
            "Started": a["start"].strftime("%H:%M:%S"),
            "Signal": a["signal"],
            "Status": a["status"].capitalize(),
            "Peak": f"{a['extreme']:g} {a['unit']}",
            "Readings": a["readings"],
            "State": "Ongoing" if a["ongoing"] else "Ended",
        }
        for a in alerts
    ]
    st.dataframe(rows, hide_index=True, width="stretch")


@st.fragment(run_every=INTERVAL_SECONDS if state.running else None)
def dashboard():
    if state.running:
        take_reading()
    if not state.readings:
        st.info("No readings yet. Press Start to begin.")
        return

    df = to_frame(state.readings)
    st.caption(
        f"{'Live' if state.running else 'Paused'} · {df['activity'].iloc[-1].capitalize()} · "
        f"{len(df)} of up to {MAX_READINGS} readings stored"
    )
    for column, signal in zip(st.columns(2, gap="large"), SIGNALS):
        with column:
            show_signal(df, signal)
    show_alerts(df)
    with st.expander("Recent readings"):
        st.dataframe(df.tail(20).iloc[::-1], hide_index=True, width="stretch")


st.title("Pulsewear")
st.caption("Simulated sensor data for demonstration only. Not medical advice.")

with st.sidebar:
    st.header("Controls")
    st.button(
        "Pause" if state.running else "Start",
        on_click=toggle_running, type="primary", width="stretch", key="toggle",
    )
    st.button("Reset", on_click=reset, width="stretch", key="reset")
    activity = st.radio("Activity", ["rest", "exercise"], format_func=str.capitalize, key="activity")
    random_anomalies = st.toggle("Random anomalies", value=True, key="random_anomalies")
    st.button(
        "Trigger anomaly", on_click=lambda: state.simulator.trigger_anomaly(),
        width="stretch", key="anomaly",
    )
    readings = state.readings
    st.download_button(
        "Download CSV",
        data=lambda: to_frame(readings).to_csv(index=False),
        file_name="pulsewear-readings.csv",
        mime="text/csv",
        on_click="ignore",
        width="stretch",
    )

state.simulator.activity = activity
state.simulator.random_anomalies = random_anomalies
dashboard()
