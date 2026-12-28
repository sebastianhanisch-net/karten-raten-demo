"""Zweite Fassung der Spiele und von „Karten raten“, ohne die Module der Demo (nur Brüche): Zustände sind Verlaufstexte, kein Baum, keine Informationsmengen.

Zustand: (Karte 1, Karte 2, öffentliche Karte, Verlauf Runde 1, Verlauf Runde 2). Karten sind Ränge 0 bis 2. Kuhn: p = passen/aufgeben, b = setzen/mitgehen; Leduc: c = schieben/mitgehen, r = erhöhen, f = aufgeben.
Gegenstück zu krt_games, krt_tree, krt_raten und krt_strategy."""

from fractions import Fraction as F
from functools import lru_cache


def cards_left(game, used):
    counts = [1, 1, 1] if game == "kuhn" else [2, 2, 2]
    for c in used:
        counts[c] -= 1
    total = sum(counts)
    return [(c, F(n, total)) for c, n in enumerate(counts) if n > 0]


def node(game, pub, h1, h2):
    """("p", Spieler, Aktionen) | ("chance",) | ("fold", Auszahlung an Spieler 1) | ("show", Einsatz)."""
    if game == "kuhn":
        if h1 in ("pp", "bb", "pbb"):
            return ("show", 1 if h1 == "pp" else 2)
        if h1 == "bp":
            return ("fold", F(1))
        if h1 == "pbp":
            return ("fold", F(-1))
        return ("p", len(h1) % 2, ("p", "b"))
    paid = [1, 1]
    for size, history in ((2, h1), (4, h2)):
        for k, a in enumerate(history):
            p = k % 2
            if a == "r":
                paid[p] = paid[1 - p] + size
            elif a == "c":
                paid[p] = max(paid[1 - p], paid[p])
    cur = h1 if pub is None else h2
    if cur.endswith("f"):
        folder = (len(cur) - 1) % 2
        return ("fold", F(-paid[0]) if folder == 0 else F(paid[1]))
    if cur.endswith("cc") or cur.endswith("rc"):
        return ("chance",) if pub is None else ("show", paid[0])
    if cur.endswith("r"):
        return ("p", len(cur) % 2, ("f", "c", "r") if cur.count("r") < 2 else ("f", "c"))
    return ("p", len(cur) % 2, ("c", "r"))


def step(game, pub, h1, h2, a):
    return (pub, h1 + a, h2) if (game == "kuhn" or pub is None) else (pub, h1, h2 + a)


def showdown(c0, c1, pub):
    s0, s1 = (c0 == pub, c0), (c1 == pub, c1)
    return 0 if s0 == s1 else (1 if s0 > s1 else -1)


@lru_cache(maxsize=None)
def open_value(game, c0, c1, pub, h1, h2):
    n = node(game, pub, h1, h2)
    if n[0] == "fold":
        return n[1]
    if n[0] == "show":
        return F(showdown(c0, c1, pub)) * n[1]
    if n[0] == "chance":
        return sum(pr * open_value(game, c0, c1, k, h1, h2) for k, pr in cards_left(game, (c0, c1)))
    values = [open_value(game, c0, c1, *step(game, pub, h1, h2, a)) for a in n[2]]
    return max(values) if n[1] == 0 else min(values)


@lru_cache(maxsize=None)
def guess(game, p, own, pub, h1, h2, rule="gleich"):
    acts = node(game, pub, h1, h2)[2]
    scores = []
    for a in acts:
        total = F(0)
        for other, pr in cards_left(game, (own,) + (() if pub is None else (pub,))):
            pair = (own, other) if p == 0 else (other, own)
            total += pr * open_value(game, *pair, *step(game, pub, h1, h2, a)) * (1 if p == 0 else -1)
        scores.append(total)
    top = [i for i, s in enumerate(scores) if s == max(scores)]
    if rule == "aktiv":
        top = top[-1:]
    elif rule == "passiv":
        fold = "p" if game == "kuhn" and h1.endswith("b") else "f"          # in Kuhn heißt Aufgeben nach einem Setzen "p"
        top = [i for i in top if acts[i] != fold][:1] or top[:1]
    return tuple(F(1, len(top)) if i in top else F(0) for i in range(len(acts)))


def fixed(game, kind):
    """Ein fester Gegner als Funktion (p, eigene Karte, öffentliche Karte, Verläufe) -> Wahrscheinlichkeiten in der Reihenfolge der Aktionen."""
    def strategy(p, own, pub, h1, h2):
        acts = node(game, pub, h1, h2)[2]
        if kind == "zufall":
            return tuple(F(1, len(acts)) for _ in acts)
        if kind == "immer":
            wanted = next(a for a in ("b", "r", "c") if a in acts)
        else:
            wanted = next(a for a in ("p", "f", "c") if a in acts)
        return tuple(F(int(a == wanted)) for a in acts)
    return strategy


def value(game, c0, c1, pub, h1, h2, s0, s1):
    n = node(game, pub, h1, h2)
    if n[0] == "fold":
        return n[1]
    if n[0] == "show":
        return F(showdown(c0, c1, pub)) * n[1]
    if n[0] == "chance":
        return sum(pr * value(game, c0, c1, k, h1, h2, s0, s1) for k, pr in cards_left(game, (c0, c1)))
    p = n[1]
    probs = (s0 if p == 0 else s1)(p, (c0, c1)[p], pub, h1, h2)
    return sum(q * value(game, c0, c1, *step(game, pub, h1, h2, a), s0, s1) for q, a in zip(probs, n[2]) if q)


def game_value(game, s0, s1):
    return sum(pa * pb * value(game, a, b, None, "", "", s0, s1) for a, pa in cards_left(game, ()) for b, pb in cards_left(game, (a,)))


def seat_gains(game, me, other):
    return game_value(game, me, other), -game_value(game, other, me)


def best_response(game, me, opp):
    """Beste Antwort des Spielers `me` (0 oder 1) gegen `opp`: Rekursion über die Karten, die `me` nicht kennt (Gewichte = Zufall und Züge des anderen)."""
    def walk(own, weights, pub, h1, h2):
        n = node(game, pub, h1, h2)
        sign = 1 if me == 0 else -1
        if n[0] == "fold":
            return sign * n[1] * sum(weights.values())
        if n[0] == "show":
            return sign * n[1] * sum(x * showdown(*((own, o) if me == 0 else (o, own)), pub) for o, x in weights.items())
        if n[0] == "chance":
            total = F(0)
            for k in range(3):
                after = {o: x * dict(cards_left(game, (own, o))).get(k, F(0)) for o, x in weights.items()}
                after = {o: x for o, x in after.items() if x}
                if after:
                    total += walk(own, after, k, h1, h2)
            return total
        if n[1] == me:
            return max(walk(own, weights, *step(game, pub, h1, h2, a)) for a in n[2])
        total = F(0)
        for i, a in enumerate(n[2]):
            after = {o: x * opp(1 - me, o, pub, h1, h2)[i] for o, x in weights.items()}
            if any(after.values()):
                total += walk(own, after, *step(game, pub, h1, h2, a))
        return total

    return sum(walk(own, {o: pr * q for o, q in cards_left(game, (own,))}, None, "", "") for own, pr in cards_left(game, ()))


def as_function(game, T, strategy):
    """Eine Strategie der Demo (`st[p][i][a]`) als Funktion dieser Fassung; die Zuordnung geht über den Schlüssel der Informationsmenge."""
    def lookup(p, own, pub, h1, h2):
        key = (p, own, h1) if game == "kuhn" else (p, own, pub, h1 if pub is not None else "", h2 if pub is not None else h1)
        return tuple(F(x) for x in strategy[p][T.ikeys[p][key]])
    return lookup
