"""Randfälle: fehlende oder veraltete Datei, Zahlenformat nahe null, Lagen ohne Einsatz, Schwellen der Verdikte."""

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import krt_constants as C
import krt_evaluation as E
import krt_tables as TB

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def test_number_format_has_no_minus_zero_and_uses_the_comma():
    assert E.de(-0.00025) == "0,00" and E.de(0.00025) == "0,00" and E.de(-0.00025, sign=True) == "0,00"
    assert E.de(-0.5) == "−0,50" and E.de(0.1875, sign=True) == "+0,19" and E.de(0.2) == "0,20"


def test_posterior_only_for_bets_of_the_other():
    for key, p, card, hist in C.SITUATIONS:
        assert (E.posterior(key) is None) == (not hist.endswith("b")), key


def test_unknown_situation_is_rejected():
    with pytest.raises(KeyError):
        E.world_view("3-bube")


def test_tables_are_rejected_when_the_computing_code_changed(tmp_path):
    good = TB.load_tables()
    assert good is not None and good["erzeuger"] == TB.source_hash()
    stale = tmp_path / "tables.json"
    stale.write_text(json.dumps({**good, "erzeuger": "anders"}), encoding="utf-8")
    assert TB.load_tables(stale) is None
    stale.write_text(json.dumps({**good, "schritte": 500}), encoding="utf-8")
    assert TB.load_tables(stale) is None
    stale.write_text("{kaputt", encoding="utf-8")
    assert TB.load_tables(stale) is None
    assert TB.load_tables(tmp_path / "fehlt.json") is None


def _clear_caches():
    for cached in (E.tree, E.guess, E.equilibrium, E.numbers, E.probe_rows):
        cached.cache_clear()


def test_app_without_tables_warns_and_still_shows_kuhn(monkeypatch):
    monkeypatch.setattr(TB, "load_tables", lambda *a, **k: None)
    _clear_caches()
    try:
        at = AppTest.from_file(APP, default_timeout=180)
        at.run()
        assert not at.exception, [str(e) for e in at.exception]
        assert any("data/tables.json" in w.value for w in at.warning)
        assert [m.label for m in at.metric if m.label.startswith(("Raten", "Gleichgewicht"))] == ["Raten (Kuhn)", "Gleichgewicht (Kuhn)"]
    finally:
        _clear_caches()


def test_a_difference_below_the_threshold_counts_as_equal():
    kind, text = E.verdict_gain("zufall", {"kuhn": (0.104, 0.100), "leduc": (0.100, 0.104)})
    assert kind == "info" and "gleich viel" in text
