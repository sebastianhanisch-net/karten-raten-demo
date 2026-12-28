"""Rechnet das Leduc-Gleichgewicht vor (CFR⁺, 1 000 Schritte) und prüft, ob die Vergleiche der Demo eine Störung der Auszahlungen um 1e-12 überstehen.

Schreibt data/tables.json: die Durchschnittsstrategie, dazu für jede Störung die Gewinne (Mittel beider Sitze, Chips je Hand) des gestörten Gleichgewichts gegen die festen Gegner,
seine Ausnutzbarkeit und den Gewinn von „Raten“ gegen ihn, jeweils auf dem ungestörten Baum ausgewertet.

Aufruf (im Demo-Ordner, mit dem Test-venv):  python tools/make_grid.py      (vier CFR⁺-Läufe, je rund 15 s)"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import krt_cfr as CFR  # noqa: E402
import krt_constants as C  # noqa: E402
import krt_evaluation as E  # noqa: E402
import krt_games as G  # noqa: E402
import krt_raten as R  # noqa: E402
import krt_tables as TB  # noqa: E402
import krt_tree as TR  # noqa: E402

DELTA = 1e-12
PERTURBATIONS = ("jedes zweite Blatt plus", "Vorzeichen abwechselnd", "Vorzeichen aus Knotennummer")


def signs(T, name):
    """Je Endknoten +1, -1 oder 0 (deterministisch, ohne Zufallsquelle)."""
    out, n = [0] * T.n, 0
    for h in range(T.n):
        if T.kind[h] != "t":
            continue
        if name == PERTURBATIONS[0]:
            out[h] = 1 if n % 2 == 0 else 0
        elif name == PERTURBATIONS[1]:
            out[h] = 1 if n % 2 == 0 else -1
        else:
            out[h] = 1 if ((h * 2654435761) >> 11) & 1 else -1
        n += 1
    return out


def solve(name=None):
    """CFR⁺ auf einem eigenen Baum; mit `name` sind die Gleitkomma-Auszahlungen um DELTA gestört."""
    T = TR.build(G.Leduc())
    if name is not None:
        s = signs(T, name)
        T.payf = [None if v is None else v + DELTA * s[h] for h, v in enumerate(T.payf)]
    solver = CFR.CFRSolver(T, "cfrplus")
    for _ in range(C.LEDUC_STEPS):
        solver.step()
    return solver.average()


def gains_of(profile):
    """Gewinne des Gleichgewichts gegen die festen Gegner und von „Raten“ gegen ihn, auf dem ungestörten Baum."""
    T = E.tree("leduc")
    eq = profile
    out = {"gg": {opp: E.gains(T, eq, opp, eq)[2] for opp in ("zufall", "immer", "aufgeber", "kennt")}}
    out["raten_gegen_gg"] = {rule: E.gains(T, R.guess_strategy(T, rule), "gg", eq)[2] for rule in R.TIE_RULES}
    return {k: {kk: float(vv) for kk, vv in v.items()} for k, v in out.items()}


def main():
    start = time.time()
    profile = solve()
    T = E.tree("leduc")
    b0, b1 = E.best_response_gains(T, profile)
    data = {"erzeuger": TB.source_hash(), "schritte": C.LEDUC_STEPS, "ausnutzbarkeit_summe": -(b0 + b1), "profil": profile, "stoerungen": []}
    data["ungestoert"] = gains_of(profile)
    print(f"ungestört fertig ({time.time() - start:.0f} s), Ausnutzbarkeit (Summe) {data['ausnutzbarkeit_summe']:.6f}", flush=True)
    for name in PERTURBATIONS:
        data["stoerungen"].append({"name": name, "delta": DELTA, **gains_of(solve(name))})
        print(f"Störung „{name}“ fertig ({time.time() - start:.0f} s)", flush=True)
    TB.write_tables(data)
    print(f"geschrieben: {TB.TABLES_FILE}")


if __name__ == "__main__":
    main()
