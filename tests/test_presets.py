"""Presets: vollständig, gültige Werte, Standard-Preset = Standardeinstellungen; der Befund jedes Presets-Hilfetexts."""

from fractions import Fraction as F

import krt_constants as C
import krt_evaluation as E
import krt_presets as P


def test_every_preset_has_help_and_all_keys_with_valid_values():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert preset["gegner"] in C.OPPONENT_CHOICES and preset["lage"] in C.SITUATION_KEYS, name
        assert C.PRESET_HELP[name]


def test_the_first_preset_is_the_default():
    first = C.PRESETS[next(iter(C.PRESETS))]
    assert first == {"gegner": C.DEFAULT_OPPONENT, "lage": C.DEFAULT_SITUATION}


def test_setting_specs_cover_every_preset_key_and_the_defaults_are_allowed():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    for spec in P.SETTING_SPECS.values():
        assert spec.default in spec.choices


def test_the_opponent_choices_are_a_subset_of_the_table():
    assert set(C.OPPONENT_CHOICES) < set(C.OPPONENTS) and set(C.OPPONENTS) == set(C.OPPONENT_LABELS) == set(C.OPPONENT_CLAUSES)


def test_what_the_preset_help_claims():
    kuhn = E.numbers()["kuhn"]
    assert kuhn["kennt"]["raten"][2] < kuhn["kennt"]["gg"][2]                        # „Nie bluffen“: wer die Strategie kennt, gewinnt gegen Raten
    assert all(w["values"][0] > w["values"][1] for w in E.world_view("1-bube")["worlds"])   # der Bube passt in beiden Welten
    assert kuhn["zufall"]["raten"][2] > kuhn["zufall"]["gg"][2]                      # „Gegen Zufall gewinnt Raten“
    assert E.world_view("2-dame-b")["card"] == 1 and E.world_view("2-dame-b")["hist"] == "b"
    assert kuhn["aufgeber"]["gg"][2] > kuhn["aufgeber"]["raten"][2] == F(0)          # „Gegen den, der immer aufgibt“
    assert E.world_view("2-bube-p")["choice"] == [F(1), F(0)]                        # Raten blufft nicht
