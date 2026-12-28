"""Konstanten: Regler-Werte, Gegner, Lagen, Presets und Farben. Keine Zufallsquelle: die Demo rechnet alles aus (kein Seed)."""

from fractions import Fraction as Fr

# --- Gleichgewicht ------------------------------------------------------------------------------------------------------------------------------------
KUHN_ALPHA = Fr(1, 6)          # Mitglied der Gleichgewichtsfamilie von Kuhn-Poker: Bube setzt mit 1/6, König mit 1/2 (Mitte der Familie alpha in [0, 1/3])
LEDUC_STEPS = 1000             # CFR⁺-Schritte für das Gleichgewicht in Leduc (vorgerechnet: data/tables.json, tools/make_grid.py)
TABLE_SOURCES = ("krt_games.py", "krt_tree.py", "krt_cfr.py")   # ändert sich eine davon, ist data/tables.json veraltet

GAMES = ("kuhn", "leduc")
GAME_NAMES = {"kuhn": "Kuhn (3 Karten)", "leduc": "Leduc (größeres Spiel)"}

# --- Gegner -------------------------------------------------------------------------------------------------------------------------------------------
# Reihenfolge der Tabelle; der Regler zeigt die vier aus OPPONENT_CHOICES (ohne „immer“).
OPPONENTS = ("zufall", "immer", "aufgeber", "gg", "kennt")
OPPONENT_CHOICES = ("zufall", "aufgeber", "gg", "kennt")
DEFAULT_OPPONENT = "kennt"
OPPONENT_LABELS = {
    "zufall": "spielt zufällig",
    "immer": "setzt und erhöht immer",
    "aufgeber": "gibt bei Einsatz immer auf",
    "gg": "spielt im Gleichgewicht",
    "kennt": "kennt die Strategie",
}
# Nebensatz für die Kernfrage („Was holt Raten gegen jemanden, der …?“): das Verb steht am Ende
OPPONENT_CLAUSES = {
    "zufall": "zufällig spielt",
    "immer": "immer setzt und erhöht",
    "aufgeber": "bei Einsatz immer aufgibt",
    "gg": "im Gleichgewicht spielt",
    "kennt": "die Strategie kennt",
}
OPPONENT_HELP = (
    "zufällig: jede erlaubte Aktion gleich wahrscheinlich. gibt bei Einsatz immer auf: setzt nie selbst, gibt bei jedem Einsatz auf. im Gleichgewicht: Kuhn das Mitglied der "
    "Gleichgewichtsfamilie mit α = 1/6, Leduc CFR⁺ nach 1 000 Schritten. kennt die Strategie: spielt die beste Antwort auf genau die Strategie, gegen die gewertet wird (Raten bzw. Gleichgewicht)."
)

# --- Lagen (nur Kuhn) ----------------------------------------------------------------------------------------------------------------------------------
CARD_NAMES = ("Bube", "Dame", "König")
CARD_SHORT = ("B", "D", "K")
# (Schlüssel, Sitz 0/1, eigene Karte, Verlauf); p = Passen, b = Setzen
SITUATIONS = tuple(
    (f"{p + 1}-{key}{('-' + h) if h else ''}", p, card, h)
    for p, h in ((0, ""), (0, "pb"), (1, "p"), (1, "b"))
    for card, key in enumerate(("bube", "dame", "koenig"))
)
SITUATION_KEYS = tuple(s[0] for s in SITUATIONS)
DEFAULT_SITUATION = "1-bube"
HISTORY_TEXT = {
    (0, ""): "Sie beginnen, erster Zug",
    (0, "pb"): "Sie beginnen, Sie haben gepasst, der andere hat gesetzt",
    (1, "p"): "Der andere beginnt und hat gepasst",
    (1, "b"): "Der andere beginnt und hat gesetzt",
}
# Lagen, die die App hervorhebt: die Dame gegen einen Einsatz und der Bube, der selbst setzen könnte
HIGHLIGHT = ("1-dame-pb", "2-dame-b", "1-bube", "2-bube-p")

# --- Presets -------------------------------------------------------------------------------------------------------------------------------------------
PRESETS = {
    "Nie bluffen": {"gegner": "kennt", "lage": "1-bube"},
    "Gegen Zufall gewinnt Raten": {"gegner": "zufall", "lage": "2-dame-b"},
    "Gegen den, der immer aufgibt": {"gegner": "aufgeber", "lage": "2-bube-p"},
}
PRESET_HELP = {
    "Nie bluffen": "Wer die Strategie von „Raten“ kennt, gewinnt gegen sie. Oben steht der Bube im ersten Zug: Er passt in beiden geratenen Welten.",
    "Gegen Zufall gewinnt Raten": "Gegen einen Gegner, der zufällig spielt, holt Raten mehr als das Gleichgewicht. Oben steht die Dame, nachdem der andere gesetzt hat.",
    "Gegen den, der immer aufgibt": "Gegen jemanden, der bei jedem Einsatz aufgibt, holt das Gleichgewicht mehr: Raten blufft nicht. Oben steht der Bube, nachdem der andere gepasst hat.",
}

# --- Farben (Kategorien 1 und 2 der Referenzpalette) ---------------------------------------------------------------------------------------------------
COLOR_GUESS = "#257de0"
COLOR_EQUILIBRIUM = "#f47230"
HIGHLIGHT_BAND = "rgba(128,128,128,0.13)"
GAIN_RANGE = (-0.75, 1.75)     # feste y-Achse des Balkendiagramms: Gegner vergleichbar (kleinster Wert -0,6, größter +1,63 über alle Gegner und Regeln)
