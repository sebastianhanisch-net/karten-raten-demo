"""Jede Zahl der README (und die Zahlen der App-Texte) wird hier nachgerechnet; README-Sätze werden wörtlich wiedergefunden."""

import importlib.util
from fractions import Fraction as F
from pathlib import Path

import pytest

import krt_cfr as CFR
import krt_constants as C
import krt_evaluation as E
import krt_games as G
import krt_kuhn as KU
import krt_raten as R
import krt_tables as TB
import krt_texts as T
import krt_tree as TR

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
ALPHAS = (F(0), F(1, 6), F(1, 3))


def has(*fragments):
    for fragment in fragments:
        assert fragment in README, fragment


def mean(game, opp, who="raten", rule="gleich"):
    return E.numbers(rule)[game][opp][who][2]


def fmt(x):
    return E.de(x, sign=True)


# --- Tabelle „Gewinn je Hand“ ------------------------------------------------------------------------------------------------------------------------------
NAMES = {"zufall": "spielt zufällig", "immer": "setzt und erhöht immer", "aufgeber": "gibt bei Einsatz immer auf", "gg": "spielt im Gleichgewicht", "kennt": "kennt die Strategie"}


@pytest.mark.parametrize("opp", C.OPPONENTS)
def test_readme_table_of_gains(opp):
    cells = [fmt(mean(g, opp, w)) for g in C.GAMES for w in ("raten", "gg")]
    has(f"| {NAMES[opp]} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} |")


def test_the_gains_as_exact_fractions_for_the_guessing_side():
    assert [mean("kuhn", o) for o in ("zufall", "immer", "aufgeber", "gg", "kennt")] == [F(3, 16), F(1, 3), F(0), F(-1, 48), F(-1, 6)]
    assert [mean("leduc", o) for o in ("zufall", "immer", "aufgeber", "kennt")] == [F(2861, 2880), F(22, 15), F(1, 5), F(-1, 2)]
    assert mean("leduc", "gg") == pytest.approx(-0.0332, abs=2e-4)


def test_exploitability_as_sum_and_mean():
    assert -2 * mean("kuhn", "kennt") == F(1, 3) and -2 * mean("leduc", "kennt") == 1
    has("1/3 in Kuhn und 1 in Leduc")


# --- Verhalten beim Raten -----------------------------------------------------------------------------------------------------------------------------------
def test_queen_always_calls_and_jack_never_bets_in_kuhn():
    rows = {r["key"]: r for r in E.strategy_rows()}
    assert rows["1-dame-pb"]["raten"] == 1 and rows["2-dame-b"]["raten"] == 1
    assert rows["1-bube"]["raten"] == 0 and rows["2-bube-p"]["raten"] == 0
    assert rows["1-dame-pb"]["gg"] == F(1, 2) and rows["2-dame-b"]["gg"] == F(1, 3) and rows["1-bube"]["gg"] == F(1, 6) and rows["2-bube-p"]["gg"] == F(1, 3)
    differing = [r["key"] for r in rows.values() if r["raten"] != r["gg"]]
    assert len(differing) == 5 and len(rows) == 12
    has("In 5 von 12 Lagen")


def test_jack_without_a_pair_never_raises_in_leduc():
    tree, guess = E.tree("leduc"), E.guess("leduc")
    cases = [(p, i) for p in (0, 1) for i, (_, card, pub, _, _) in enumerate(tree.ilist[p]) if card == 0 and pub != 0 and "r" in tree.iacts[p][i]]
    assert len(cases) == 44
    assert all(guess[p][i][tree.iacts[p][i].index("r")] == 0 for p, i in cases)
    has("in keiner von 44 Lagen")


def test_queen_without_a_pair_folds_against_a_bet_in_20_of_44_leduc_cases():
    tree, guess = E.tree("leduc"), E.guess("leduc")
    cases = [(p, i) for p in (0, 1) for i, (_, card, pub, _, _) in enumerate(tree.ilist[p]) if card == 1 and pub != 1 and "f" in tree.iacts[p][i]]
    folding = [(p, i) for p, i in cases if guess[p][i][tree.iacts[p][i].index("f")] > 0]
    assert (len(folding), len(cases)) == (20, 44)
    has("in 20 von 44 Lagen auf")


def test_with_the_active_tie_rule_the_missing_bluff_weighs_more():
    """Gegenprobe zum Experiment (α = 1/6): wird bei Gleichstand immer gesetzt, nimmt der Bluff mehr weg als die Dame."""
    tree, base, eq = E.tree("kuhn"), E.guess("kuhn", "aktiv"), E.equilibrium("kuhn")
    means = {}
    for name in ("bluff", "dame"):
        st = [list(side) for side in base]
        for p, card, hist in E.PROBE_CHANGES[name]:
            i = tree.ikeys[p][(p, card, hist)]
            st[p][i] = eq[p][i]
        a, b = E.best_response_gains(tree, st)
        means[name] = (a + b) / 2
    assert means["bluff"] > means["dame"]
    has("wird bei Gleichstand immer gesetzt, ist es umgekehrt")


def test_a_bet_means_king_in_three_of_four_cases():
    """Gegen das Gleichgewicht (α = 1/6) liegt hinter einem Einsatz gegen die Dame in 3 von 4 Fällen der König."""
    for key in ("1-dame-pb", "2-dame-b"):
        post = E.posterior(key)
        assert post["weights"] == [F(1, 4), F(3, 4)] and post["mean"] == [F(-1), F(-1)]
    has("in 3 von 4 Fällen")


# --- Die Lücke und die Regeln dahinter ------------------------------------------------------------------------------------------------------------------------
def test_tie_rules():
    assert [mean("kuhn", "gg", rule=r) for r in R.TIE_RULES] == [F(-1, 48), F(0), F(-1, 24)]
    for rule in R.TIE_RULES:
        assert [E.numbers(rule)["kuhn"]["kennt"]["raten"][i] for i in (0, 1, 2)] == [F(-1, 6)] * 3
    assert [mean("leduc", "kennt", rule=r) for r in R.TIE_RULES] == [F(-1, 2), F(-3, 5), F(-13, 30)]
    for rule in R.TIE_RULES:
        assert mean("kuhn", "aufgeber", rule=rule) == 0 and mean("leduc", "aufgeber", rule=rule) == F(1, 5)
    assert [fmt(mean("leduc", "zufall", rule=r)) for r in R.TIE_RULES] == ["+0,99", "+1,22", "+0,71"]
    assert abs(float(mean("leduc", "zufall", rule="passiv")) - float(mean("leduc", "zufall", "gg"))) < E.SAME
    has("+0,99 / +1,22 / +0,71", "−0,50 / −0,60 / −0,43", "−0,02 / 0,00 / −0,04")


def test_the_loss_against_every_kuhn_equilibrium_is_only_the_tie_rule():
    """Die Werte sind in α affin: die Randwerte reichen für die ganze Familie."""
    tree = E.tree("kuhn")
    for alpha in ALPHAS:
        eq = KU.family_profile(tree, alpha)
        assert E.gains(tree, E.guess("kuhn", "aktiv"), "gg", eq)[2] == 0
        assert E.gains(tree, E.guess("kuhn", "aktiv"), "gg", eq)[:2] == (F(-1, 18), F(1, 18))
    assert [E.gains(tree, E.guess("kuhn"), "gg", KU.family_profile(tree, a))[2] for a in (F(0), F(1, 3))] == [F(-1, 72), F(-1, 36)]
    has("gegen jedes Gleichgewicht der Familie")


def test_kuhn_family_ranges_for_the_equilibrium():
    tree = E.tree("kuhn")
    ranges = {}
    for opp in ("zufall", "immer", "aufgeber"):
        values = [E.gains(tree, KU.family_profile(tree, a), opp, None)[2] for a in ALPHAS]
        ranges[opp] = (min(values), max(values))
    assert ranges == {"zufall": (F(1, 9), F(1, 6)), "immer": (F(1, 9), F(1, 9)), "aufgeber": (F(1, 9), F(2, 9))}
    has("zwischen 0,11 und 0,17", "zwischen 0,11 und 0,22")


def test_long_comparison():
    tree, aktiv = E.tree("kuhn"), E.guess("kuhn", "aktiv")
    against_equilibrium = E.gains(tree, aktiv, "gg", E.equilibrium("kuhn"))
    against_best = E.best_response_gains(tree, aktiv)
    assert [E.de(x, 3, sign=True) for x in against_equilibrium[:2]] == ["−0,056", "+0,056"]
    assert [E.de(x, 3) for x in against_best] == ["−0,167", "−0,167"]
    has("−0,056 / +0,056", "−0,083 / −0,166", "−0,167 / −0,167")


def test_the_first_seat_value_of_minus_one_twelfth_needs_partial_calling_and_a_passive_king():
    """Erster Sitz gegen die beste Antwort: −1/12 (Long u. a.) entsteht nur, wenn die Dame nach Pass und Setzen in 1/4 bis 1/2 der Fälle mitgeht und der König nie eröffnet;
    eröffnet der König zur Hälfte, nur bei genau 1/2; eröffnet er immer, nie."""
    tree, base = E.tree("kuhn"), E.guess("kuhn")
    hits = {}
    for king in (F(0), F(1, 2), F(1)):
        hit = []
        for k in range(61):
            q = F(k, 60)
            st = [list(side) for side in base]
            st[0][tree.ikeys[0][(0, 1, "pb")]] = [1 - q, q]
            st[0][tree.ikeys[0][(0, 2, "")]] = [1 - king, king]
            if E.best_response_gains(tree, st)[0] == F(-1, 12):
                hit.append(q)
        hits[king] = (min(hit), max(hit)) if hit else None
    assert hits == {F(0): (F(1, 4), F(1, 2)), F(1, 2): (F(1, 2), F(1, 2)), F(1): None}
    has("in einem Viertel bis zur Hälfte")


def test_the_first_seat_reaches_the_game_value_without_any_bluff():
    tree = E.tree("kuhn")
    st = [list(side) for side in E.guess("kuhn")]
    st[0][tree.ikeys[0][(0, 1, "pb")]] = [F(2, 3), F(1, 3)]
    st[0][tree.ikeys[0][(0, 2, "")]] = [F(1), F(0)]
    assert E.best_response_gains(tree, st)[0] == F(-1, 18)
    assert st[0][tree.ikeys[0][(0, 0, "")]] == [1, 0]
    has("ganz ohne Bluff")


def test_probe_numbers_and_the_weight_of_the_two_rules():
    rows = E.probe_rows()
    assert [r["mean"] for r in rows] == [F(-1, 6), F(-5, 36), F(-5, 72), F(-1, 24), F(0)]
    for row in rows:
        has(f"| {row['name']} | {fmt(row['mean'])} |")


def test_the_queen_weighs_more_for_every_grid_value_of_alpha():
    """Die Ersetzungen mit dem Gleichgewicht zu jedem α = 0, 1/60, …, 1/3 (21 Werte): die Dame nimmt in allen mehr weg als der Bluff."""
    tree = E.tree("kuhn")
    base = E.guess("kuhn")
    wins = 0
    grid = [F(k, 60) for k in range(21)]
    for alpha in grid:
        eq = KU.family_profile(tree, alpha)
        means = {}
        for name in ("bluff", "dame"):
            st = [list(side) for side in base]
            for p, card, hist in E.PROBE_CHANGES[name]:
                i = tree.ikeys[p][(p, card, hist)]
                st[p][i] = eq[p][i]
            a, b = E.best_response_gains(tree, st)
            means[name] = (a + b) / 2
        wins += means["dame"] > means["bluff"]
    assert grid[-1] == F(1, 3) and (wins, len(grid)) == (21, 21)
    has("21 von 21")


# --- Robustheit: andere Gleichgewichte und gestörte Auszahlungen ----------------------------------------------------------------------------------------------
def test_leduc_gains_over_all_equilibria():
    O = pytest.importorskip("seqform_oracle")
    tree = E.tree("leduc")
    values = [O.game_value(tree, 0), O.game_value(tree, 1)]
    ranges = {}
    for opp in ("zufall", "immer", "aufgeber"):
        fixed = R.fixed_strategy(tree, opp)
        lo0, hi0 = O.equilibrium_gain_range(tree, 0, values[0], fixed)
        lo1, hi1 = O.equilibrium_gain_range(tree, 1, values[1], fixed)
        ranges[opp] = ((lo0 + lo1) / 2, (hi0 + hi1) / 2)
    expected = {"zufall": (0.542, 0.746), "immer": (0.226, 0.377), "aufgeber": (0.570, 0.573)}
    for opp, (lo, hi) in expected.items():
        assert ranges[opp] == pytest.approx((lo, hi), abs=2e-3), opp
        ours = float(mean("leduc", opp))
        gg = float(mean("leduc", opp, "gg"))
        assert ranges[opp][0] - 1e-3 <= gg <= ranges[opp][1] + 1e-3
        assert (ours > ranges[opp][1]) if opp != "aufgeber" else (ours < ranges[opp][0])      # Vorzeichen des Vergleichs gleich für jedes Gleichgewicht
    has("0,54 bis 0,75", "0,23 bis 0,38", "0,570 bis 0,573")
    # Gewinn von Raten gegen ein beliebiges Gleichgewicht (gelost): immer negativ
    guess = E.guess("leduc")
    lo1, hi1 = O.equilibrium_gain_range(tree, 1, values[1], guess)
    lo0, hi0 = O.equilibrium_gain_range(tree, 0, values[0], guess)
    worst, best = -(hi1 + hi0) / 2, -(lo1 + lo0) / 2
    assert best < 0 and worst == pytest.approx(-0.040, abs=2e-3) and best == pytest.approx(-0.031, abs=2e-3)
    has("−0,040 bis −0,031")


def test_kuhn_comparisons_hold_for_every_equilibrium():
    """In Kuhn sind die Werte affin in α: an den Rändern α = 0 und 1/3 geprüft."""
    tree = E.tree("kuhn")
    for alpha in (F(0), F(1, 3)):
        eq = KU.family_profile(tree, alpha)
        for opp in ("zufall", "immer"):
            assert mean("kuhn", opp) > E.gains(tree, eq, opp, None)[2]
        assert mean("kuhn", "aufgeber") < E.gains(tree, eq, "aufgeber", None)[2]
        assert E.gains(tree, E.guess("kuhn"), "gg", eq)[2] < 0
        assert mean("kuhn", "kennt") < E.gains(tree, eq, "kennt", eq)[2]


def test_perturbed_payoffs_move_the_leduc_gains_by_less_than_one_thousandth_and_flip_nothing():
    data = TB.load_tables()
    base = data["ungestoert"]
    assert len(data["stoerungen"]) == 3 and all(s["delta"] == 1e-12 for s in data["stoerungen"])
    for shaken in data["stoerungen"]:
        for opp, value in shaken["gg"].items():
            assert abs(value - base["gg"][opp]) < 1e-3, (shaken["name"], opp)
        for rule, value in shaken["raten_gegen_gg"].items():
            assert abs(value - base["raten_gegen_gg"][rule]) < 1e-3
        assert shaken["gg"]["zufall"] < float(mean("leduc", "zufall"))
        assert shaken["gg"]["immer"] < float(mean("leduc", "immer"))
        assert shaken["gg"]["aufgeber"] > float(mean("leduc", "aufgeber"))
        assert shaken["gg"]["kennt"] > float(mean("leduc", "kennt"))
        assert shaken["raten_gegen_gg"]["gleich"] < 0
    has("um weniger als 0,001")


def test_the_data_file_belongs_to_a_fresh_cfr_plus_run():
    """Neu rechnen (CFR⁺, 1 000 Schritte, rund 15 s): gleiche Werte im Band (Plattformrundung), Ausnutzbarkeit 0,0005 als Summe beider Sitze."""
    data = TB.load_tables()
    tree = TR.build(G.Leduc())
    solver = CFR.CFRSolver(tree, "cfrplus")
    for _ in range(C.LEDUC_STEPS):
        solver.step()
    fresh = solver.average()
    first, second = E.best_response_gains(E.tree("leduc"), fresh)
    assert -(first + second) == pytest.approx(data["ausnutzbarkeit_summe"], rel=0.05)
    assert E.de(data["ausnutzbarkeit_summe"], 4) == "0,0005"
    for opp in ("zufall", "immer", "aufgeber"):
        assert E.gains(E.tree("leduc"), fresh, opp, fresh)[2] == pytest.approx(data["ungestoert"]["gg"][opp], abs=1e-3)
    has("0,0005 Chips je Hand")


def test_leduc_tree_sizes():
    tree = E.tree("leduc")
    assert (tree.n, tree.nterm, tree.ninfo) == (1939, 1116, [144, 144])
    has("1.939 Knoten", "144 Informationsmengen je Spieler")


# --- README-Aufbau, App-Texte ------------------------------------------------------------------------------------------------------------------------------
def test_readme_live_link_and_structure():
    assert README.splitlines()[2] == "**[→ Demo live ausprobieren](https://sebastianhanisch-karten-raten-demo.streamlit.app/)**"
    for heading in ("## Warum dieses Problem", "## Modell", "## Methodik", "## Befunde (gemessen, keine Behauptungen)", "## Ehrliche Grenzen",
                    "## Befunde und Korrekturen gegenüber dem Plan", "## Tests", "## Dateistruktur", "## Bewusst nicht umgesetzt", "## Lokal ausführen"):
        assert heading in README, heading


def test_app_texts_numbers():
    for fragment in ("−0,056 / +0,056", "−0,083 / −0,166", "−0,167 / −0,167", "0,0005", "um weniger als 0,001", "10⁻¹²", "S. 140"):
        assert fragment in T.ASSUMPTIONS_MARKDOWN, fragment
    assert "drei Karten" in T.INTRO and "sechs Karten" in T.INTRO
    assert len([g for g in C.OPPONENTS]) == 5 and "fünf Gegner" in T.INTRO


def test_all_files_of_the_readme_table_exist():
    for line in README.split("## Dateistruktur")[1].split("\n## ")[0].splitlines():
        if line.startswith("| `"):
            name = line.split("`")[1]
            assert (ROOT / name).exists(), name


def test_test_count_in_readme_is_current():
    spec = importlib.util.find_spec("pytest")
    assert spec is not None
    import re
    import subprocess
    import sys

    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(ROOT / "tests")], capture_output=True, text=True, cwd=ROOT, timeout=600).stdout
    count = int(re.search(r"(\d+) tests collected", out).group(1))
    has(f"{count} Tests")
