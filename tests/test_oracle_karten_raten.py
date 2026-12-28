"""Orakel: jede Rechnung der Demo gegen einen anderen Rechenweg (tests/independent.py, Aufzählung reiner Strategien, lineares Programm)."""

import itertools
from fractions import Fraction as F

import pytest

import independent as I
import krt_evaluation as E
import krt_raten as R
import krt_strategy as S

GAMES = ("kuhn", "leduc")


def _min_max_by_enumeration(T, root):
    """Wert eines Teilbaums bei offenen Karten als max_x min_y über ALLE reinen Strategien (je Knoten eine Entscheidung, weil beide alles sehen)."""
    mine, other = [], []
    stack = [root]
    while stack:
        h = stack.pop()
        if T.kind[h] == "p":
            (mine if T.player[h] == 0 else other).append(h)
        stack.extend(T.kids[h])

    def play(h, choice):
        if T.kind[h] == "t":
            return T.pay[h]
        if T.kind[h] == "c":
            return sum(pr * play(c, choice) for pr, c in zip(T.prob[h], T.kids[h]))
        return play(T.kids[h][choice[h]], choice)

    values = []
    for x in itertools.product(*[range(len(T.kids[h])) for h in mine]):
        base = dict(zip(mine, x))
        values.append(min(play(root, {**base, **dict(zip(other, y))}) for y in itertools.product(*[range(len(T.kids[h])) for h in other])))
    return max(values)


def test_open_card_values_match_pure_strategy_enumeration_in_kuhn():
    T = E.tree("kuhn")
    vals = R.open_values(T)
    for h in T.kids[0]:                                   # je Kartenpaarung der Baum ab der Wurzel
        assert _min_max_by_enumeration(T, h) == vals[h]


def test_open_card_values_match_pure_strategy_enumeration_in_leduc_second_round():
    """Die zweite Setzrunde (öffentliche Karte bekannt) ist klein genug zum Aufzählen: jeder 7. Knoten direkt nach der öffentlichen Karte."""
    T = E.tree("leduc")
    vals = R.open_values(T)
    after_public_card = [c for h in range(T.n) if T.kind[h] == "c" and T.depth[h] > 0 and T.parent[h] >= 0 and T.kind[T.parent[h]] == "p" for c in T.kids[h]]
    assert len(after_public_card) > 100
    for h in after_public_card[::7]:
        assert _min_max_by_enumeration(T, h) == vals[h]


@pytest.mark.parametrize("game", GAMES)
@pytest.mark.parametrize("rule", R.TIE_RULES)
def test_guess_strategy_matches_the_second_implementation_in_every_situation(game, rule):
    """Baum gegen Verlaufstext, Zufallsgewichte gegen Kartenzählung: dieselbe Wahl in jeder Informationsmenge (Kuhn 12, Leduc 288)."""
    T = E.tree(game)
    mine = E.guess(game, rule)
    checked = 0
    for p in (0, 1):
        for i, key in enumerate(T.ilist[p]):
            if game == "kuhn":
                _, card, h = key
                expected = I.guess(game, p, card, None, h, "", rule)
            else:
                _, card, pub, h1, h = key
                expected = I.guess(game, p, card, pub, h1 if pub is not None else h, h if pub is not None else "", rule)
            assert tuple(mine[p][i]) == expected, (game, rule, key)
            checked += 1
    assert checked == {"kuhn": 12, "leduc": 288}[game]


@pytest.mark.parametrize("game", GAMES)
def test_gains_against_fixed_opponents_match_the_second_implementation(game):
    T = E.tree(game)
    guessing = I.as_function(game, T, E.guess(game))
    for kind in R.FIXED_KINDS:
        first, second, mean = E.gains(T, E.guess(game), kind, None)
        assert (first, second) == I.seat_gains(game, guessing, I.fixed(game, kind))
        assert mean == (first + second) / 2


@pytest.mark.parametrize("game", GAMES)
def test_best_response_matches_the_second_implementation(game):
    T = E.tree(game)
    for strategy in (E.guess(game), R.fixed_strategy(T, "zufall"), R.fixed_strategy(T, "immer"), R.fixed_strategy(T, "aufgeber")):
        opp = I.as_function(game, T, strategy)
        first, second = E.best_response_gains(T, strategy)
        assert first == -I.best_response(game, 1, opp)
        assert second == -I.best_response(game, 0, opp)


def _pure_strategies(T, p):
    for choice in itertools.product(*[range(n) for n in T.nact[p]]):
        yield [[F(int(a == choice[i])) for a in range(T.nact[p][i])] for i in range(T.ninfo[p])]


@pytest.mark.parametrize("name", ["raten", "gleichgewicht", "zufall", "aufgeber"])
def test_kuhn_best_response_matches_the_enumeration_of_all_pure_strategies(name):
    T = E.tree("kuhn")
    strategy = {"raten": E.guess("kuhn"), "gleichgewicht": E.equilibrium("kuhn")}.get(name) or R.fixed_strategy(T, name)
    first = min(S.profile_value(T, [strategy[0], y]) for y in _pure_strategies(T, 1))          # die beste Antwort des zweiten Spielers
    second = min(-S.profile_value(T, [x, strategy[1]]) for x in _pure_strategies(T, 0))
    assert E.best_response_gains(T, strategy) == (first, second)


def test_linear_program_confirms_both_game_values():
    O = pytest.importorskip("seqform_oracle")
    kuhn = E.tree("kuhn")
    assert O.game_value(kuhn, 0) == pytest.approx(-1 / 18, abs=1e-9)
    assert O.game_value(kuhn, 1) == pytest.approx(1 / 18, abs=1e-9)
    leduc = E.tree("leduc")
    value = O.game_value(leduc, 0)
    assert value == pytest.approx(-0.085606, abs=1e-5)
    assert O.game_value(leduc, 1) == pytest.approx(-value, abs=1e-8)
    first, _ = E.seat_gains(leduc, E.equilibrium("leduc"), E.equilibrium("leduc"))
    assert first == pytest.approx(value, abs=5e-4)        # CFR⁺ nach 1 000 Schritten liegt nahe am Spielwert aus dem linearen Programm
