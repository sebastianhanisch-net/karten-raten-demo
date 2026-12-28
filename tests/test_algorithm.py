"""Kern von „Karten raten“ gegen Handrechnung: die zwölf Kuhn-Lagen in Brüchen, die Werte der Welten, die Gewichte und die Gleichstandsregeln."""

from fractions import Fraction as F

import pytest

import krt_constants as C
import krt_evaluation as E
import krt_raten as R

# Anteil „setzen“ bzw. „mitgehen“ je Lage (Gleichstand gelost), von Hand gerechnet: Bube setzt nie und gibt immer auf, Dame passt vor dem eigenen Einsatz und geht immer mit, König setzt
# beim eigenen Einsatz mit Wahrscheinlichkeit 1/2 (Gleichstand: beides bringt +1) und geht immer mit.
BY_HAND = {
    "1-bube": F(0), "1-dame": F(0), "1-koenig": F(1, 2),
    "1-bube-pb": F(0), "1-dame-pb": F(1), "1-koenig-pb": F(1),
    "2-bube-p": F(0), "2-dame-p": F(0), "2-koenig-p": F(1, 2),
    "2-bube-b": F(0), "2-dame-b": F(1), "2-koenig-b": F(1),
}
# Mittel je Aktion (passen/aufgeben, setzen/mitgehen) je Lage, von Hand
MEANS_BY_HAND = {
    "1-bube": (F(-1), F(-2)), "1-dame": (F(0), F(-1, 2)), "1-koenig": (F(1), F(1)),
    "1-bube-pb": (F(-1), F(-2)), "1-dame-pb": (F(-1), F(0)), "1-koenig-pb": (F(-1), F(2)),
    "2-bube-p": (F(-1), F(-2)), "2-dame-p": (F(0), F(-1, 2)), "2-koenig-p": (F(1), F(1)),
    "2-bube-b": (F(-1), F(-2)), "2-dame-b": (F(-1), F(0)), "2-koenig-b": (F(-1), F(2)),
}


@pytest.mark.parametrize("key", C.SITUATION_KEYS)
def test_the_twelve_kuhn_situations_by_hand(key):
    view = E.world_view(key)
    assert tuple(view["mean"]) == MEANS_BY_HAND[key]
    assert view["choice"][1] == BY_HAND[key] and sum(view["choice"]) == 1
    assert len(view["worlds"]) == 2 and all(w["weight"] == F(1, 2) for w in view["worlds"])
    assert {w["other"] for w in view["worlds"]} == {0, 1, 2} - {view["card"]}


def test_the_hand_example_of_the_plan_bube_and_queen():
    bube = E.world_view("1-bube")
    assert [w["values"] for w in bube["worlds"]] == [[F(-1), F(-2)], [F(-1), F(-2)]]        # Setzen wird offen immer mitgegangen: -2, Passen -1
    queen = E.world_view("1-dame-pb")
    assert {w["other"]: w["values"] for w in queen["worlds"]} == {0: [F(-1), F(2)], 2: [F(-1), F(-2)]}
    assert queen["mean"] == [F(-1), F(0)]                                                   # Mitgehen 0 gegen Aufgeben -1


def test_world_weights_do_not_depend_on_what_the_other_did():
    """Nach einem Setzen des anderen bleiben die beiden Welten je halb: die Gewichte kommen nur aus den Karten."""
    for key in ("1-dame-pb", "2-dame-b"):
        assert [w["weight"] for w in E.world_view(key)["worlds"]] == [F(1, 2), F(1, 2)]


def test_world_weights_in_leduc_are_bayes_over_the_cards():
    """Öffentliche Karte König, eigene Dame: Vom Deck bleiben zwei Buben, eine Dame, ein König, also 1/2, 1/4, 1/4."""
    T = E.tree("leduc")
    key = (0, 1, 2, "cc", "")
    wl = R.worlds(T, R.open_values(T), R.chance_reach(T), 0, T.ikeys[0][key])
    assert sorted(w for _, w, _ in wl) == [F(1, 4), F(1, 4), F(1, 2)]


@pytest.mark.parametrize(
    "scores, acts, rule, expected",
    [
        ([F(1), F(1)], ["p", "b"], "gleich", [F(1, 2), F(1, 2)]),
        ([F(1), F(1)], ["p", "b"], "aktiv", [F(0), F(1)]),
        ([F(1), F(1)], ["p", "b"], "passiv", [F(1), F(0)]),
        ([F(2), F(2), F(2)], ["f", "c", "r"], "aktiv", [F(0), F(0), F(1)]),
        ([F(2), F(2), F(2)], ["f", "c", "r"], "passiv", [F(0), F(1), F(0)]),          # Aufgeben nur, wenn nichts anderes gleich gut ist
        ([F(3), F(1), F(1)], ["f", "c", "r"], "passiv", [F(1), F(0), F(0)]),
        ([F(0), F(1), F(2)], ["f", "c", "r"], "gleich", [F(0), F(0), F(1)]),
    ],
)
def test_tie_rules(scores, acts, rule, expected):
    assert R.pick(scores, acts, rule) == expected


def test_passive_tie_after_a_bet_in_kuhn_calls_instead_of_folding():
    """Nach einem Setzen ist „p“ das Aufgeben: Bei Gleichstand nimmt „passiv“ das Mitgehen, ohne Einsatz das Passen."""
    assert R.pick([F(0), F(0)], ["p", "b"], "passiv", after_bet=True) == [F(0), F(1)]
    assert R.pick([F(0), F(0)], ["p", "b"], "passiv") == [F(1), F(0)]
    assert [R._after_bet(k) for k in ((0, 1, "pb"), (1, 1, "b"), (1, 0, "p"), (0, 0, ""))] == [True, True, False, False]


def test_unknown_tie_rule_and_opponent_are_rejected():
    with pytest.raises(ValueError):
        R.pick([F(0), F(1)], ["p", "b"], "zufaellig")
    with pytest.raises(ValueError):
        R.fixed_strategy(E.tree("kuhn"), "blufft")


@pytest.mark.parametrize("game", ["kuhn", "leduc"])
def test_fixed_opponents_are_what_their_names_say(game):
    T = E.tree(game)
    for p in (0, 1):
        for i in range(T.ninfo[p]):
            acts = T.iacts[p][i]
            aggressive = R.fixed_strategy(T, "immer")[p][i]
            assert aggressive[acts.index(next(a for a in ("b", "r", "c") if a in acts))] == 1
            giving_up = R.fixed_strategy(T, "aufgeber")[p][i]
            assert not any(a in ("b", "r") and giving_up[k] for k, a in enumerate(acts))
            if "f" in acts:
                assert giving_up[acts.index("f")] == 1
            assert R.fixed_strategy(T, "zufall")[p][i] == [F(1, len(acts))] * len(acts)


def test_strategies_are_probability_distributions():
    for game in ("kuhn", "leduc"):
        for rule in R.TIE_RULES:
            for side in E.guess(game, rule):
                assert all(sum(row) == 1 and min(row) >= 0 for row in side)
