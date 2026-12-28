"""Verdikte an handgesetzten Werten und an den berechneten: jede Art, jede Zahl im Text, jeder Zweig."""

from fractions import Fraction as F

import pytest

import krt_constants as C
import krt_evaluation as ev


def test_more_in_both_games_is_success_and_names_the_numbers():
    kind, text = ev.verdict_gain("zufall", {"kuhn": (F(3, 16), F(5, 36)), "leduc": (F(1), F(7, 10))})
    assert kind == "success" and "**mehr**" in text
    assert "Raten holt in Kuhn **+0,19**, in Leduc **+1,00** Chips je Hand" in text and "das Gleichgewicht in Kuhn **+0,14**, in Leduc **+0,70**" in text


def test_less_against_the_folder_explains_the_missing_bluff():
    kind, text = ev.verdict_gain("aufgeber", {"kuhn": (F(0), F(1, 6)), "leduc": (F(1, 5), F(57, 100))})
    assert kind == "warning" and "**weniger**" in text
    assert "Raten holt in Kuhn **0,00**, in Leduc **+0,20**" in text and "In Kuhn setzt Raten mit Bube und Dame nie selbst" in text


def test_the_reason_is_only_given_against_the_folder():
    kind, text = ev.verdict_gain("immer", {"kuhn": (F(0), F(1, 6)), "leduc": (F(1, 5), F(57, 100))})
    assert kind == "warning" and "Bluff" not in text


def test_against_the_one_who_knows_the_strategy():
    kind, text = ev.verdict_gain("kennt", {"kuhn": (F(-1, 6), F(0)), "leduc": (F(-1, 2), -0.00025)})
    assert kind == "warning" and "**gewinnt gegen Raten**" in text and "in Kuhn **−0,17**, in Leduc **−0,50**" in text
    assert "gewinnt er nichts" in text and "Es holt in Kuhn **0,00**, in Leduc **0,00**" in text
    _, other = ev.verdict_gain("kennt", {"kuhn": (F(-1, 6), F(0)), "leduc": (F(-1, 2), -0.05)})
    assert "gewinnt er weniger" in other


def test_against_the_equilibrium():
    kind, text = ev.verdict_gain("gg", {"kuhn": (F(-1, 48), F(0)), "leduc": (-0.033, 0.0)})
    assert kind == "warning" and "**verliert Raten**: in Kuhn **−0,02**, in Leduc **−0,03**" in text and "Gleichstandsregel" in text


def test_mixed_direction_is_info():
    kind, text = ev.verdict_gain("zufall", {"kuhn": (F(2, 10), F(1, 10)), "leduc": (F(1, 10), F(2, 10))})
    assert kind == "info" and "hängt es am Spiel" in text


@pytest.mark.parametrize("opponent", C.OPPONENT_CHOICES)
def test_computed_verdicts_of_the_app(opponent):
    """Die Verdikte, die die App wirklich zeigt: Art je Gegner (success nur gegen den Zufall, sonst warning)."""
    kind, _ = ev.verdict_gain(opponent, ev.gain_values(opponent))
    assert kind == {"zufall": "success", "aufgeber": "warning", "gg": "warning", "kennt": "warning"}[opponent]


def _probe(base, bluff, call, both, all_three):
    return [{"mean": m} for m in (base, bluff, call, both, all_three)]


def test_probe_verdict_branches_and_numbers():
    kind, text = ev.verdict_probe(_probe(F(-1, 6), F(-5, 36), F(-5, 72), F(-1, 24), F(0)))
    assert kind == "info" and "Bei gelostem Gleichstand wiegt das **ständige Mitgehen** der Dame hier schwerer" in text
    for number in ("**0,17**", "sind es noch 0,14", "noch 0,07", "beides zusammen 0,04", "wie im Gleichgewicht 0,00"):
        assert number in text
    assert "**fehlende Bluffen** wiegt" in ev.verdict_probe(_probe(F(-1, 6), F(0), F(-1, 8), F(0), F(0)))[1]
    assert "ähnlich schwer" in ev.verdict_probe(_probe(F(-1, 6), F(-1, 10), F(-1, 10), F(0), F(0)))[1]


def test_probe_rows_of_the_app():
    rows = ev.probe_rows()
    assert [r["mean"] for r in rows] == [F(-1, 6), F(-5, 36), F(-5, 72), F(-1, 24), F(0)]
    assert [(r["seat1"], r["seat2"]) for r in rows] == [(F(-1, 6), F(-1, 6)), (F(-5, 36), F(-5, 36)), (F(-1, 12), F(-1, 18)), (F(-1, 18), F(-1, 36)), (F(-1, 18), F(1, 18))]
