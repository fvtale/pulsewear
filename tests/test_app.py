from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def app():
    test = AppTest.from_file(str(Path(__file__).parent.parent / "app.py"), default_timeout=30)
    return test.run()


def test_starts_with_a_reading(app):
    assert not app.exception
    assert len(app.session_state.readings) == 1
    assert [m.label for m in app.metric][::2] == ["Heart rate", "Temperature"]


def test_pause_stops_readings_and_reset_clears_them(app):
    app.button(key="toggle").click().run()
    count = len(app.session_state.readings)
    app.run()
    assert len(app.session_state.readings) == count
    app.button(key="reset").click().run()
    assert not app.exception
    assert len(app.session_state.readings) == 0
    assert "Press Start" in app.info[0].value


def test_reset_keeps_selected_activity(app):
    app.radio(key="activity").set_value("exercise").run()
    app.button(key="reset").click().run()
    assert not app.exception
    assert app.session_state.simulator.activity == "exercise"
