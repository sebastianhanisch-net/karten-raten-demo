"""PDF-Export (fpdf2, Kernschriften): Einstellungen, Gewinne gegen alle Gegner und die Verdikte. Erst nach Klick erzeugt."""

from fpdf import FPDF

import krt_constants as C
from krt_evaluation import de

_REPLACE = {"–": "-", "—": "-", "−": "-", "„": '"', "“": '"', "”": '"', "‚": ",", "’": "'", "‘": "'", "α": "alpha", "⁺": "+", "⁻": "-", "¹": "1", "²": "2", "…": "...", "→": "->", "≈": "~"}


def latin(text: str) -> str:
    """Kernschriften kennen nur Latin-1 (Umlaute gehören dazu): Sonderzeichen ersetzen, Markdown-Zeichen entfernen."""
    for a, b in _REPLACE.items():
        text = text.replace(a, b)
    return text.replace("**", "").replace("`", "").encode("latin-1", "replace").decode("latin-1")


def build_pdf(opponent: str, numbers: dict, verdicts: list) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(0, 8, latin("Karten raten: warum nicht einfach raten, was der andere hat?"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, latin(f"Gewählter Gegner: {C.OPPONENT_LABELS[opponent]}. Gewinne in Chips je Hand, im Mittel beider Sitze; Gleichstand beim Raten wird gelost."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11)
    pdf.multi_cell(0, 6, "Alle Gegner", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    for game in C.GAMES:
        for opp in C.OPPONENTS:
            cell = numbers[game][opp]
            if cell["raten"] is None or cell["gg"] is None:
                continue
            pdf.multi_cell(0, 5, latin(f"{C.GAME_NAMES[game]}, Gegner {C.OPPONENT_LABELS[opp]}: Raten {de(cell['raten'][2], sign=True)}, Gleichgewicht {de(cell['gg'][2], sign=True)}"),
                           new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11)
    pdf.multi_cell(0, 6, "Verdikte", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    for _, text in verdicts:
        pdf.multi_cell(0, 5, latin(text), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4, latin("Kuhn- und Leduc-Poker sind Lehrspiele. Eigene Rechnung; die Gleichgewichtswerte in Leduc sind eine Näherung (CFR mit 1 000 Schritten)."), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
