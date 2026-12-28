"""Smoke-Test über AppTest: Start, jedes Preset und jede Schaltfläche, jeder Gegner und jede Lage, Permalink (auch ungültig), Kennzahlen und Verdikt der Kernfrage."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import krt_constants as C

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(params=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in (params or {}).items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_app_loads_and_shows_the_default_case():
    at = _app()
    assert at.title[0].value.startswith("🃏 Karten raten")
    values = {m.label: m.value for m in at.metric}
    assert values["Raten (Kuhn)"] == "−0,17" and values["Gleichgewicht (Kuhn)"] == "0,00" and values["Raten (Leduc)"] == "−0,50"
    assert len(at.warning) == 1 and "gewinnt gegen Raten" in at.warning[0].value


def test_delta_of_the_metric_keeps_an_ascii_minus():
    """Streamlit färbt das Delta nur dann rot, wenn es mit dem ASCII-Minus beginnt."""
    at = _app()
    delta = next(m for m in at.metric if m.label == "Raten (Kuhn)").delta
    assert delta.startswith("-0,17")


def test_every_button_works():
    labels = [b.label for b in _app().button]
    assert "PDF erstellen" in labels and set(C.PRESETS) <= set(labels)
    for index, label in enumerate(labels):
        at = _app()
        at.button[index].click().run(timeout=TIMEOUT)
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_pdf_is_created_on_click():
    at = _app()
    at.button(key="pdf_button").click().run(timeout=TIMEOUT)
    assert not at.exception
    assert bytes(at.session_state["pdf_bytes"]).startswith(b"%PDF")


@pytest.mark.parametrize("opponent", C.OPPONENT_CHOICES)
def test_every_opponent(opponent):
    at = _app()
    at.sidebar.selectbox(key="gegner_select").set_value(opponent).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert any(f"gegen jemanden, der {C.OPPONENT_CLAUSES[opponent]}?" in m.value for m in at.markdown if "Kernfrage" in m.value)


def test_every_situation():
    at = _app()
    for key in C.SITUATION_KEYS:
        at.selectbox(key="lage_select").set_value(key).run(timeout=TIMEOUT)
        assert not at.exception, (key, [str(e) for e in at.exception])


def test_permalink_is_read_and_invalid_values_are_ignored():
    at = _app({"gegner": "aufgeber", "lage": "2-bube-p"})
    assert at.session_state["gegner_select"] == "aufgeber" and at.session_state["lage_select"] == "2-bube-p"
    at = _app({"gegner": "unsinn", "lage": "9-x"})
    assert at.session_state["gegner_select"] == C.DEFAULT_OPPONENT and at.session_state["lage_select"] == C.DEFAULT_SITUATION


def test_the_three_presets_give_the_verdicts_of_their_names():
    expected = {"Nie bluffen": "warning", "Gegen Zufall gewinnt Raten": "success", "Gegen den, der immer aufgibt": "warning"}
    for name, kind in expected.items():
        at = _app()
        at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
        assert not at.exception
        verdicts = [v.value for v in getattr(at, kind) if "Raten" in v.value]
        assert verdicts, (name, kind)
