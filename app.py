"""Karten raten: warum nicht einfach raten, was der andere hat? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 1 der Reihe „Spiele mit verdeckter Information“. Perfect-Information Monte-Carlo (PIMC) in Kuhn- und Leduc-Poker: je mögliche Gegnerkarte mit offenen Karten rechnen und die Aktion mit dem
größten Mittel wählen, verglichen mit dem Gleichgewicht gegen verschiedene Gegner.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pandas  # noqa: F401  (vor Plotly laden: beim Kaltstart sah Plotly sonst ein halb geladenes pandas)
import streamlit as st

import krt_constants as C
import krt_evaluation as E
import krt_texts as T
from krt_layout import dunkles_design, kopf_css
from krt_presets import SETTING_SPECS, init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params
from krt_visualization import build_gain, build_strategy

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Karten raten – Sebastian Hanisch", layout="wide")


def show(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


def table(rows):
    st.dataframe(rows, hide_index=True, width="stretch")


def chips(x) -> str:
    return E.de(x, sign=True)


def metric_delta(diff) -> dict:
    """Delta der Kennzahl: Streamlit erkennt das Vorzeichen nur am ASCII-Minus; ein Unterschied unter der Gleichauf-Schwelle bekommt keine Farbe."""
    if abs(float(diff)) < E.SAME:
        return {"delta": "gleichauf mit Gleichgewicht", "delta_color": "off"}
    return {"delta": f"{chips(diff).replace(E.MINUS, '-')} gegenüber Gleichgewicht", "delta_color": "normal"}


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in krt_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🃏 Karten raten: warum nicht einfach raten, was der andere hat?")
st.markdown(T.INTRO)

with st.expander("So funktioniert Karten raten", expanded=True):
    st.markdown(T.EXPLAINER)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.selectbox("Gegner", list(C.OPPONENT_CHOICES), key="gegner_select", format_func=C.OPPONENT_LABELS.get, help=C.OPPONENT_HELP)
    st.caption("Alles wird ausgerechnet, nichts gewürfelt: kein Zufalls-Seed.")

opponent = st.session_state["gegner_select"]
numbers = E.numbers()
verdicts = []      # Verdikte für den PDF-Export

# --- Kopfansicht: die geratenen Welten -----------------------------------------------------------------------------------------------------------------
st.markdown("## 🎯 Ergebnis: Was die geratenen Welten sagen (Kuhn)")
key = st.selectbox("Lage", list(C.SITUATION_KEYS), key="lage_select",
                   format_func=lambda k: f"{C.CARD_NAMES[E.situation(k)[2]]} · {C.HISTORY_TEXT[(E.situation(k)[1], E.situation(k)[3])]}")
sync_query_params({k: st.session_state[k] for k in SETTING_SPECS})
view = E.world_view(key)
actions = view["actions"]

m1, m2 = st.columns(2)
m1.metric("Ihre Karte", C.CARD_NAMES[view["card"]])
m2.metric("Karte des anderen", "verdeckt")
cols = st.columns(len(view["worlds"]))
for col, world in zip(cols, view["worlds"]):
    with col:
        st.markdown(f"**Geratene Welt: {C.CARD_NAMES[world['other']]}** (Gewicht {E.de(world['weight'] * 100, 0)} %)")
        table([{"Ihre Aktion": name, "Wert bei offenen Karten (Chips)": chips(v)} for name, v in zip(actions, world["values"])])
st.markdown("**Mittel über die Welten** (Chips je Hand in dieser Lage)")
eq_share = view["equilibrium"]
table([{"Ihre Aktion": name, "Mittel": chips(m), "Raten spielt": f"{E.de(c * 100, 0)} %", "Gleichgewicht spielt": f"{E.de(q * 100, 0)} %"}
       for name, m, c, q in zip(actions, view["mean"], view["choice"], eq_share)])
post = E.posterior(key)
if post is not None:
    others = [C.CARD_NAMES[w["other"]] for w in view["worlds"]]
    st.markdown(
        "**Was der Einsatz verrät:** Gegen das Gleichgewicht gewichtet man die Welten nach seinem Setzen: "
        + ", ".join(f"{name} {E.de(w * 100, 0)} %" for name, w in zip(others, post["weights"]))
        + ". Damit liegen die Mittel bei "
        + " und ".join(f"{chips(m)} ({name})" for name, m in zip(actions, post["mean"]))
        + (". Beide Aktionen sind dann gleich gut, deshalb kann das Gleichgewicht sie mischen." if post["mean"][0] == post["mean"][1] else ".")
        + " Raten bleibt bei der halben Gewichtung."
    )

# --- Was die Strategie tut -------------------------------------------------------------------------------------------------------------------------------
st.markdown("## 🧠 Was die Strategie tut (Kuhn)")
rows = E.strategy_rows()
st.plotly_chart(build_strategy(rows), width="stretch", key="strategy_chart")
st.caption("Fett auf grauem Band: die **Dame** gegen einen Einsatz (Raten geht immer mit) und der **Bube**, der selbst setzen könnte (Raten setzt nie). Sitz 1 = Sie beginnen, Sitz 2 = der andere beginnt.")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------------------
st.markdown(f"## ❓ Kernfrage: Was holt Raten gegen jemanden, der {C.OPPONENT_CLAUSES[opponent]}?")
values = E.gain_values(opponent)
missing = [C.GAME_NAMES[g] for g in C.GAMES if g not in values]
if missing:
    st.warning("Das vorgerechnete Gleichgewicht (data/tables.json) fehlt oder gehört zu einem anderen Rechencode: `python tools/make_grid.py` ausführen. "
               "Die Vergleiche für " + ", ".join(missing) + " fehlen dann.")
metrics = st.columns(4)
for i, game in enumerate(g for g in C.GAMES if g in values):
    raten, gg = values[game]
    label = "Kuhn" if game == "kuhn" else "Leduc"
    metrics[2 * i].metric(f"Raten ({label})", chips(raten), **metric_delta(raten - gg))
    metrics[2 * i + 1].metric(f"Gleichgewicht ({label})", chips(gg), delta="Referenz", delta_color="off")
if len(values) == 2:
    verdict = E.verdict_gain(opponent, values)
    verdicts.append(verdict)
    show(verdict)
if values:
    st.plotly_chart(build_gain(values), width="stretch", key="gain_chart")
    st.caption("Gewinn in Chips je Hand, Mittel beider Sitze (der Anfangseinsatz jedes Spielers ist 1 Chip). Rechts dieselbe Frage im größeren Leduc-Poker.")

st.markdown("**Alle Gegner**")
table([
    {"Gegner": C.OPPONENT_LABELS[opp], **{
        f"{who} ({'Kuhn' if game == 'kuhn' else 'Leduc'})": (chips(numbers[game][opp][k][2]) if numbers[game][opp][k] is not None else "–")
        for game in C.GAMES for who, k in (("Raten", "raten"), ("Gleichgewicht", "gg"))}}
    for opp in C.OPPONENTS
])

if st.button("PDF erstellen", key="pdf_button"):
    from krt_pdf_export import build_pdf

    st.session_state["pdf_bytes"] = build_pdf(opponent, numbers, verdicts)
    st.session_state["pdf_opponent"] = opponent
if st.session_state.get("pdf_bytes") and st.session_state.get("pdf_opponent") == opponent:
    st.download_button("⬇️ PDF herunterladen", st.session_state["pdf_bytes"], file_name="karten-raten.pdf", mime="application/pdf", key="pdf_download")

st.markdown("---")

# --- Experiment ------------------------------------------------------------------------------------------------------------------------------------------
st.subheader("🔬 Experiment: Liegt es am Bluffen oder am Mitgehen? (Kuhn)")
st.caption("Raten wird in einzelnen Lagen durch die Wahl des Gleichgewichts (α = 1/6) ersetzt; gemessen wird gegen den, der die neue Strategie kennt.")
probe = E.probe_rows()
table([{"Strategie": r["name"], "erster Sitz": chips(r["seat1"]), "zweiter Sitz": chips(r["seat2"]), "Mittel": chips(r["mean"])} for r in probe])
show(E.verdict_probe(probe))

st.markdown("---")

# --- Grenzen ---------------------------------------------------------------------------------------------------------------------------------------------
with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(T.ASSUMPTIONS_MARKDOWN)
    st.markdown("**Gleichstandsregel: Gewinn von Raten je Regel** (Mittel beider Sitze)")
    by_rule = {rule: E.numbers(rule) for rule in ("gleich", "aktiv", "passiv")}
    table([
        {"Gegner": C.OPPONENT_LABELS[opp], **{
            f"{name} ({'Kuhn' if game == 'kuhn' else 'Leduc'})": (chips(by_rule[rule][game][opp]["raten"][2]) if by_rule[rule][game][opp]["raten"] is not None else "–")
            for game in C.GAMES for rule, name in (("gleich", "gelost"), ("aktiv", "aktiv"), ("passiv", "passiv"))}}
        for opp in C.OPPONENTS
    ])

st.markdown(T.RELATED)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.MATH_MARKDOWN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
