"""Kennzahlen und Verdikte. Alle Gewinne in Chips je Hand, im Mittel beider Sitze (der Anfangseinsatz jedes Spielers ist 1 Chip).

„Raten“ und die festen Gegner sind exakte Brüche, das Kuhn-Gleichgewicht ebenfalls; das Leduc-Gleichgewicht (CFR⁺) ist Gleitkomma. Verdikte sind reine Funktionen (Art, Text)."""

from functools import lru_cache

import krt_constants as C
import krt_games as G
import krt_kuhn as KU
import krt_raten as R
import krt_strategy as S
import krt_tables as TB
import krt_tree as TR

SAME = 0.005            # Unterschiede unter diesem Betrag (Chips je Hand) gelten als gleichauf
MINUS = "−"             # Minuszeichen in Anzeigetexten


# --- Zahlenformat ------------------------------------------------------------------------------------------------------------------------------------
def de(x, digits: int = 2, sign: bool = False) -> str:
    """Zahl mit Dezimalkomma und echtem Minuszeichen; „−0,00“ wird nie ausgegeben. Mit `sign` steht bei positiven Werten ein Plus."""
    value = float(x)
    text = f"{abs(value):.{digits}f}".replace(".", ",")
    if float(f"{abs(value):.{digits}f}") == 0:
        return text
    if value < 0:
        return MINUS + text
    return "+" + text if sign else text


# --- Bausteine -----------------------------------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=None)
def tree(game: str):
    return TR.build(G.Kuhn(3) if game == "kuhn" else G.Leduc())


@lru_cache(maxsize=None)
def guess(game: str, rule: str = "gleich"):
    return R.guess_strategy(tree(game), rule)


@lru_cache(maxsize=None)
def equilibrium(game: str):
    """Kuhn: das Familienmitglied α = 1/6 (exakt). Leduc: CFR⁺ nach 1 000 Schritten aus data/tables.json; None, wenn die Datei fehlt oder veraltet ist."""
    T = tree(game)
    if game == "kuhn":
        return KU.family_profile(T, C.KUHN_ALPHA)
    data = TB.load_tables()
    if data is None:
        return None
    return data["profil"]


def _as_float(st):
    return [[[float(x) for x in row] for row in side] for side in st]


def _match(a, b):
    """Zwei Strategien im selben Zahlentyp (sind eine davon Gleitkommazahlen, beide Gleitkomma)."""
    if isinstance(a[0][0][0], float) or isinstance(b[0][0][0], float):
        return _as_float(a), _as_float(b)
    return a, b


def seat_gains(T, me, opp) -> tuple:
    """Gewinn von `me` je Hand als erster und als zweiter Spieler gegen `opp` (beide Strategien für beide Plätze)."""
    me, opp = _match(me, opp)
    first = S.profile_value(T, [me[0], opp[1]])
    second = -S.profile_value(T, [opp[0], me[1]])
    return first, second


def best_response_gains(T, me) -> tuple:
    """Gewinn von `me` je Hand als erster und als zweiter Spieler gegen den, der seine Strategie kennt (beste Antwort)."""
    b1, _ = S.best_response(T, me, 1)
    b0, _ = S.best_response(T, me, 0)
    return -b1, -b0


def gains(T, me, opponent: str, eq) -> tuple:
    """(erster Sitz, zweiter Sitz, Mittel) von `me` gegen den Gegner `opponent`; `eq` ist das Gleichgewicht für den Gegner „gg“."""
    if opponent == "kennt":
        first, second = best_response_gains(T, me)
    elif opponent == "gg":
        first, second = seat_gains(T, me, eq)
    else:
        first, second = seat_gains(T, me, R.fixed_strategy(T, opponent))
    return first, second, (first + second) / 2


@lru_cache(maxsize=None)
def numbers(rule: str = "gleich") -> dict:
    """Alle Gewinne: numbers[Spiel][Gegner] = {"raten": (Sitz 1, Sitz 2, Mittel), "gg": (…) oder None}. Fehlt das Leduc-Gleichgewicht, sind dessen Spalten None."""
    out = {}
    for game in C.GAMES:
        T, eq = tree(game), equilibrium(game)
        out[game] = {}
        for opp in C.OPPONENTS:
            if opp == "gg" and eq is None:
                out[game][opp] = {"raten": None, "gg": None}
                continue
            raten = gains(T, guess(game, rule), opp, eq)
            gg = gains(T, eq, opp, eq) if eq is not None else None
            out[game][opp] = {"raten": raten, "gg": gg}
    return out


# --- Kopfansicht: eine Lage in Kuhn ------------------------------------------------------------------------------------------------------------------
def situation(key: str) -> tuple:
    for s in C.SITUATIONS:
        if s[0] == key:
            return s
    raise KeyError(key)


def action_names(hist: str) -> tuple:
    """Namen der beiden Aktionen in Kuhn: vor einem Einsatz passen oder setzen, gegen einen Einsatz aufgeben oder mitgehen."""
    return ("aufgeben", "mitgehen") if hist.endswith("b") else ("passen", "setzen")


def world_view(key: str) -> dict:
    """Die geratenen Welten einer Lage: je Welt die Karte des anderen, ihr Gewicht und der Wert jeder Aktion bei offenen Karten; dazu die Mittel, die Wahl beim Raten und im Gleichgewicht."""
    _, p, card, hist = situation(key)
    T = tree("kuhn")
    i = T.ikeys[p][(p, card, hist)]
    wl = R.worlds(T, R.open_values(T), R.chance_reach(T), p, i)
    worlds = [{"other": _other_card(T, h, p), "weight": w, "values": values} for h, w, values in wl]
    scores = R.action_scores(wl)
    return {
        "seat": p, "card": card, "hist": hist, "actions": action_names(hist), "worlds": worlds, "mean": scores,
        "choice": R.pick(scores, T.iacts[p][i], "gleich"), "equilibrium": equilibrium("kuhn")[p][i],
    }


def _other_card(T, node: int, p: int) -> int:
    """Die Karte des anderen Spielers am Knoten: Die Vorfahren führen zum Zufallsknoten, dessen Ausgang die Kartenpaarung nennt."""
    h = node
    while T.parent[h] != 0:
        h = T.parent[h]
    a = T.kids[0].index(h)
    return T.acts[0][a][1 - p]


def strategy_rows() -> list:
    """Die zwölf Lagen: Anteil „setzen“ bzw. „mitgehen“ beim Raten (Gleichstand gelost) und im Gleichgewicht."""
    T = tree("kuhn")
    gs, eq = guess("kuhn"), equilibrium("kuhn")
    rows = []
    for key, p, card, hist in C.SITUATIONS:
        i = T.ikeys[p][(p, card, hist)]
        rows.append({
            "key": key, "seat": p, "card": card, "hist": hist, "action": action_names(hist)[1],
            "raten": gs[p][i][1], "gg": eq[p][i][1], "highlight": key in C.HIGHLIGHT,
        })
    return rows


# --- Experiment: nur eine Regel ändern ---------------------------------------------------------------------------------------------------------------
# Jede Änderung setzt einige Lagen von „Raten“ auf den Anteil des Gleichgewichts (α = 1/6): (Sitz, Karte, Verlauf)
PROBE_CHANGES = {
    "bluff": ((0, 0, ""), (1, 0, "p")),
    "dame": ((0, 1, "pb"), (1, 1, "b")),
    "koenig": ((0, 2, ""), (1, 2, "p")),
}
PROBE_ROWS = (
    ("Raten, unverändert", ()),
    ("Bube blufft wie im Gleichgewicht", ("bluff",)),
    ("Dame geht seltener mit, wie im Gleichgewicht", ("dame",)),
    ("beides", ("bluff", "dame")),
    ("beides, dazu der König wie im Gleichgewicht", ("bluff", "dame", "koenig")),
)


def probe_strategy(names) -> list:
    """Die Strategie „Raten“, in einigen Lagen durch das Gleichgewicht ersetzt."""
    T = tree("kuhn")
    base, eq = guess("kuhn"), equilibrium("kuhn")
    out = [list(side) for side in base]
    for name in names:
        for p, card, hist in PROBE_CHANGES[name]:
            i = T.ikeys[p][(p, card, hist)]
            out[p][i] = eq[p][i]
    return out


@lru_cache(maxsize=None)
def probe_rows() -> list:
    """Je Zeile: Name, Gewinn gegen den, der die Strategie kennt, je Sitz und im Mittel."""
    T = tree("kuhn")
    rows = []
    for name, changes in PROBE_ROWS:
        first, second = best_response_gains(T, probe_strategy(changes))
        rows.append({"name": name, "seat1": first, "seat2": second, "mean": (first + second) / 2})
    return rows


# --- Zeilen für die Anzeige -----------------------------------------------------------------------------------------------------------------------------
def gain_values(opponent: str, rule: str = "gleich") -> dict:
    """{Spiel: (Gewinn Raten, Gewinn Gleichgewicht)} im Mittel beider Sitze; ein Spiel ohne Gleichgewicht (Datei fehlt) fehlt."""
    out = {}
    for game, per in numbers(rule).items():
        cell = per[opponent]
        if cell["raten"] is not None and cell["gg"] is not None:
            out[game] = (cell["raten"][2], cell["gg"][2])
    return out


def posterior(key: str):
    """Nur für Lagen gegen einen Einsatz: die Gewichte der Welten, wenn man mitrechnet, dass der andere im Gleichgewicht gesetzt hat, und das Mittel jeder Aktion damit.
    None, wenn die Lage kein Einsatz des anderen ist oder die Gewichte nicht bestimmt sind."""
    _, p, card, hist = situation(key)
    if not hist.endswith("b"):
        return None
    T = tree("kuhn")
    i = T.ikeys[p][(p, card, hist)]
    wl = R.worlds(T, R.open_values(T), R.chance_reach(T), p, i)
    reach = S.reach_of_others(T, equilibrium("kuhn"), p)
    total = sum(reach[h] for h, _, _ in wl)
    if total == 0:
        return None
    post = [(h, reach[h] / total, values) for h, _, values in wl]
    return {"weights": [w for _, w, _ in post], "mean": R.action_scores(post)}


# --- Verdikte -----------------------------------------------------------------------------------------------------------------------------------------
def _relation(raten, gg) -> str:
    diff = float(raten) - float(gg)
    if diff > SAME:
        return "mehr"
    if diff < -SAME:
        return "weniger"
    return "gleich"


def _pair(x, y) -> str:
    return f"in Kuhn **{de(x, sign=True)}**, in Leduc **{de(y, sign=True)}**"


def verdict_gain(opponent: str, values: dict) -> tuple[str, str]:
    """Verdikt der Kernfrage für den gewählten Gegner. `values[Spiel] = (Gewinn Raten, Gewinn Gleichgewicht)`, je im Mittel beider Sitze."""
    rel = {g: _relation(*values[g]) for g in values}
    kr, kg = values["kuhn"]
    lr, lg = values["leduc"]
    head = f"Raten holt {_pair(kr, lr)} Chips je Hand, das Gleichgewicht {_pair(kg, lg)}."
    if opponent == "gg":
        if rel == {"kuhn": "weniger", "leduc": "weniger"}:
            return "warning", (f"Gegen das Gleichgewicht **verliert Raten**: {_pair(kr, lr)} Chips je Hand (Gleichgewicht gegen sich selbst: {de(kg)}). "
                               "In Kuhn geht dieser Verlust allein auf die Gleichstandsregel zurück (unten bei „Wo die Annahmen enden“).")
    if set(rel.values()) == {"mehr"}:
        return "success", f"Gegen diesen Gegner holt Raten **mehr** als das Gleichgewicht. {head}"
    if set(rel.values()) == {"weniger"}:
        text = f"Gegen diesen Gegner holt Raten **weniger** als das Gleichgewicht. {head}"
        if opponent == "aufgeber":
            text += " Wer bei jedem Einsatz aufgibt, gegen den gewinnt jeder Bluff: In Kuhn setzt Raten mit Bube und Dame nie selbst."
        if opponent == "kennt":
            nothing = abs(float(kg)) < SAME and abs(float(lg)) < SAME
            text = (f"Wer die Strategie kennt, **gewinnt gegen Raten**: Raten holt {_pair(kr, lr)} Chips je Hand. "
                    f"Gegen das Gleichgewicht gewinnt er {'nichts (in Leduc bis auf die Näherung)' if nothing else 'weniger'}: Es holt {_pair(kg, lg)}.")
        return "warning", text
    if set(rel.values()) == {"gleich"}:
        return "info", f"Gegen diesen Gegner holen beide gleich viel. {head}"
    return "info", f"Gegen diesen Gegner hängt es am Spiel. {head}"


def verdict_probe(rows: list) -> tuple[str, str]:
    """Verdikt des Experiments: welche der beiden Änderungen mehr des Verlusts gegen den, der die Strategie kennt, wegnimmt (Kuhn). `rows` in der Reihenfolge von PROBE_ROWS."""
    base, bluff, call, both, all_three = (r["mean"] for r in rows)
    gain_bluff, gain_call = float(bluff - base), float(call - base)
    head = (f"Unverändert verliert Raten **{de(-base)}** Chips je Hand. Blufft der Bube, sind es noch {de(-bluff)}; geht die Dame seltener mit, noch {de(-call)}; "
            f"beides zusammen {de(-both)}, dazu der König wie im Gleichgewicht {de(-all_three)}.")
    if gain_call > gain_bluff + SAME:
        return "info", "Bei gelostem Gleichstand wiegt das **ständige Mitgehen** der Dame hier schwerer als das fehlende Bluffen (wird bei Gleichstand immer gesetzt, ist es umgekehrt). " + head
    if gain_bluff > gain_call + SAME:
        return "info", "Das **fehlende Bluffen** wiegt hier schwerer als das ständige Mitgehen. " + head
    return "info", "Beide Regeln wiegen hier ähnlich schwer. " + head
