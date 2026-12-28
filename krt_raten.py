"""„Karten raten“ (Perfect-Information Monte Carlo, PIMC) im Grenzfall unendlich vieler Stichproben: exakt in Brüchen.

Je Karte, die der andere haben könnte, wird das Spiel mit offenen Karten gelöst. Gewählt wird die Aktion mit dem größten Mittel über diese Welten. Die Gewichte kommen nur aus der
Kartenverteilung: Was der andere bisher getan hat, ändert sie nicht. Bei Gleichstand wird gelost (Regel „gleich“); zum Vergleich gibt es „aktiv“ und „passiv“.

Einheiten: `open_values` (Wert jedes Knotens bei offenen Karten), `chance_reach` (Gewicht eines Knotens aus den Karten allein), `worlds` (die geratenen Welten einer Lage),
`action_scores` (Mittel je Aktion), `pick` (Wahl samt Gleichstandsregel), `guess_strategy` (alle Lagen), `fixed_strategy` (die festen Gegner)."""

from fractions import Fraction as Fr

TIE_RULES = ("gleich", "aktiv", "passiv")
# Wie aktiv eine Aktion ist: aufgeben < passen/schieben/mitgehen < setzen/erhöhen. In Kuhn heißt "p" nach einem Setzen aufgeben und "b" mitgehen.
ACTIVITY = {"f": 0, "p": 1, "c": 1, "b": 2, "r": 2}
FIXED_KINDS = ("zufall", "immer", "aufgeber")


def open_values(T) -> list:
    """Wert jedes Knotens aus Sicht von Spieler 0, wenn beide Seiten alle Karten sehen und bestmöglich spielen (Rückwärtsrechnung): Zufall mittelt, Spieler 0 nimmt das Maximum, Spieler 1 das Minimum."""
    val = [None] * T.n
    for h in range(T.n - 1, -1, -1):
        k = T.kind[h]
        if k == "t":
            val[h] = T.pay[h]
        elif k == "c":
            val[h] = sum(pr * val[c] for pr, c in zip(T.prob[h], T.kids[h]))
        else:
            vals = [val[c] for c in T.kids[h]]
            val[h] = max(vals) if T.player[h] == 0 else min(vals)
    return val


def chance_reach(T) -> list:
    """Wahrscheinlichkeit jedes Knotens aus den Karten allein: Produkt der Zufallswahrscheinlichkeiten auf dem Weg, Spielerzüge zählen nicht."""
    reach = [None] * T.n
    reach[0] = Fr(1)
    for h in range(T.n):
        for a, c in enumerate(T.kids[h]):
            reach[c] = reach[h] * T.prob[h][a] if T.kind[h] == "c" else reach[h]
    return reach


def worlds(T, vals, reach, p: int, i: int) -> list:
    """Die geratenen Welten der Lage (Spieler p, Informationsmenge i): je Welt (Knoten, Gewicht in der Lage, Wert jeder Aktion aus Sicht von p)."""
    nodes = T.inodes[p][i]
    total = sum(reach[h] for h in nodes)
    sign = 1 if p == 0 else -1
    return [(h, reach[h] / total, [sign * vals[c] for c in T.kids[h]]) for h in nodes]


def action_scores(world_list) -> list:
    """Mittel jeder Aktion über die Welten, gewichtet mit den Kartenwahrscheinlichkeiten."""
    n = len(world_list[0][2])
    return [sum(w * values[a] for _, w, values in world_list) for a in range(n)]


def pick(scores, acts, rule: str = "gleich", after_bet: bool = False) -> list:
    """Die Wahl als Verteilung: die Aktion mit dem größten Mittel. Bei Gleichstand gleichverteilt („gleich“), die aktivste („aktiv“) oder die passivste, wobei Aufgeben nur dann gewählt wird,
    wenn keine andere Aktion gleich gut ist („passiv“). `after_bet`: die Lage ist in Kuhn ein Einsatz des anderen, dort heißt Aufgeben „p“ (in Leduc „f“)."""
    if rule not in TIE_RULES:
        raise ValueError(rule)
    best = max(scores)
    top = [a for a, s in enumerate(scores) if s == best]
    if rule == "aktiv":
        top = [max(top, key=lambda a: ACTIVITY[acts[a]])]
    elif rule == "passiv":
        fold = "p" if after_bet else "f"
        top = [min(top, key=lambda a: (acts[a] == fold, ACTIVITY[acts[a]]))]
    return [Fr(1, len(top)) if a in top else Fr(0) for a in range(len(scores))]


def guess_strategy(T, rule: str = "gleich") -> list:
    """Die Strategie „Karten raten“ für beide Plätze, `st[p][i][a]` in Brüchen (Form wie bei den anderen Strategien)."""
    vals, reach = open_values(T), chance_reach(T)
    return [[pick(action_scores(worlds(T, vals, reach, p, i)), T.iacts[p][i], rule, _after_bet(T.ilist[p][i])) for i in range(T.ninfo[p])] for p in (0, 1)]


def _after_bet(key) -> bool:
    """Ist die Lage in Kuhn (Schlüssel: Sitz, Karte, Verlauf) ein Einsatz des anderen? Leduc (längerer Schlüssel) kennt dafür die Aktion „f“."""
    return len(key) == 3 and key[2].endswith("b")


def _fixed_choice(acts, kind: str) -> int:
    """Die Aktion der festen Gegner „immer“ (setzt und erhöht immer) und „aufgeber“ (setzt nie selbst, gibt bei jedem Einsatz auf)."""
    if kind == "immer":
        return max(range(len(acts)), key=lambda a: ACTIVITY[acts[a]])
    for wanted in ("p", "f", "c"):          # Kuhn: passen (nach einem Setzen: aufgeben); Leduc: aufgeben, sonst schieben
        if wanted in acts:
            return list(acts).index(wanted)
    raise AssertionError(acts)


def fixed_strategy(T, kind: str) -> list:
    """Einer der festen Gegner als Strategie für beide Plätze: „zufall“ (gleichverteilt), „immer“ oder „aufgeber“."""
    if kind not in FIXED_KINDS:
        raise ValueError(kind)
    out = []
    for p in (0, 1):
        rows = []
        for i in range(T.ninfo[p]):
            acts = T.iacts[p][i]
            if kind == "zufall":
                rows.append([Fr(1, len(acts))] * len(acts))
            else:
                chosen = _fixed_choice(acts, kind)
                rows.append([Fr(1) if a == chosen else Fr(0) for a in range(len(acts))])
        out.append(rows)
    return out
