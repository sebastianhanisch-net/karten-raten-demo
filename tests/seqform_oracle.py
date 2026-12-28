"""Unabhängiger Rechenweg für Tests: Sequenzform als lineares Programm (scipy/HiGHS), ohne CFR und ohne die beste Antwort der Demo.

Damit: Spielwert von Leduc und die Spanne, die der Gewinn gegen einen festen Gegner über ALLE Gleichgewichte annimmt (ein Spiel hat viele)."""

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, vstack

FLOOR_TOL = 1e-9      # so viel darf ein „Gleichgewicht“ unter den Spielwert fallen (Toleranz des Lösers)


def sequences(T, p):
    """(Zahl der Sequenzen, E, e, Nummer der Sequenz je Knoten): Nebenbedingungen E x = e des Realisierungsplans von Spieler p."""
    seq_of_node = [0] * T.n
    ids = {}
    parent_of_info = {}
    for h in range(T.n):
        for a, c in enumerate(T.kids[h]):
            if T.kind[h] == "p" and T.player[h] == p:
                i = T.info[h]
                parent_of_info.setdefault(i, seq_of_node[h])
                assert parent_of_info[i] == seq_of_node[h]          # perfektes Erinnern
                seq_of_node[c] = ids.setdefault((i, a), len(ids) + 1)
            else:
                seq_of_node[c] = seq_of_node[h]
    n = len(ids) + 1
    E = np.zeros((1 + T.ninfo[p], n))
    E[0, 0] = 1
    for i in range(T.ninfo[p]):
        E[1 + i, parent_of_info[i]] = -1
        for a in range(T.nact[p][i]):
            E[1 + i, ids[(i, a)]] = 1
    e = np.zeros(1 + T.ninfo[p])
    e[0] = 1
    return n, E, e, seq_of_node


def payoff_matrix(T):
    """A[s0, s1]: erwartete Auszahlung an Spieler 0 (mit den Zufallswahrscheinlichkeiten) der Endknoten mit diesen Sequenzen; dazu die Sequenzen beider Spieler."""
    s0, s1 = sequences(T, 0), sequences(T, 1)
    A = np.zeros((s0[0], s1[0]))
    reach = [0.0] * T.n
    reach[0] = 1.0
    for h in range(T.n):
        for a, c in enumerate(T.kids[h]):
            reach[c] = reach[h] * (T.probf[h][a] if T.kind[h] == "c" else 1.0)
        if T.kind[h] == "t":
            A[s0[3][h], s1[3][h]] += reach[h] * T.payf[h]
    return A, s0, s1


def game_value(T, p):
    """Spielwert aus Sicht von p: max_x min_y x^T A_p y über die Realisierungspläne, als LP (Dual der inneren Minimierung)."""
    A, s0, s1 = payoff_matrix(T)
    Ap, mine, other = (A, s0, s1) if p == 0 else (-A.T, s1, s0)
    n, E, e = mine[0], mine[1], mine[2]
    F, f = other[1], other[2]
    # Variablen (x, q): max f^T q  unter  F^T q <= A_p^T x, E x = e, x >= 0
    c = np.concatenate([np.zeros(n), -f])
    A_ub = hstack([csr_matrix(-Ap.T), csr_matrix(F.T)])
    A_eq = hstack([csr_matrix(E), csr_matrix((E.shape[0], len(f)))])
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(A_ub.shape[0]), A_eq=A_eq, b_eq=e, bounds=[(0, None)] * n + [(None, None)] * len(f), method="highs")
    assert res.status == 0, res.message
    return -res.fun


def equilibrium_gain_range(T, p, value, opp):
    """Kleinster und größter Gewinn von Spieler p gegen die feste Strategie `opp` (Verhaltensstrategie beider Plätze) über alle Strategien von p, die mindestens `value` garantieren."""
    A, s0, s1 = payoff_matrix(T)
    Ap, mine, other = (A, s0, s1) if p == 0 else (-A.T, s1, s0)
    n, E, e = mine[0], mine[1], mine[2]
    F, f = other[1], other[2]
    q_opp = 1 - p
    y = np.zeros(other[0])
    y[0] = 1.0
    seq = other[3]
    for h in range(T.n):
        if T.kind[h] == "p" and T.player[h] == q_opp:
            for a, c in enumerate(T.kids[h]):
                y[seq[c]] = y[seq[h]] * float(opp[q_opp][T.info[h]][a])
    obj = np.concatenate([Ap @ y, np.zeros(len(f))])
    A_ub = vstack([hstack([csr_matrix(-Ap.T), csr_matrix(F.T)]), hstack([csr_matrix((1, n)), csr_matrix(-f.reshape(1, -1))])])
    b_ub = np.concatenate([np.zeros(Ap.shape[1]), [-(value - FLOOR_TOL)]])
    A_eq = hstack([csr_matrix(E), csr_matrix((E.shape[0], len(f)))])
    out = []
    for sign in (1, -1):
        res = linprog(sign * obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=e, bounds=[(0, None)] * n + [(None, None)] * len(f), method="highs")
        assert res.status == 0, res.message
        out.append(sign * res.fun)
    return out[0], out[1]
